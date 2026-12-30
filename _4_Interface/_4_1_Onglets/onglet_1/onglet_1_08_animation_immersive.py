################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_1/                                          #
# Onglet 1.08 – Animation de publication des cartes                            #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math
import random
import threading
import time

from collections import deque
from typing import Callable

from PyQt6.QtCore import QPointF, QRectF, QTimer, pyqtSignal, Qt
from PyQt6.QtGui import QFont, QImage, QPainter
from PyQt6.QtWidgets import QWidget, QPushButton

from _4_Interface._4_3_Dessins._4_3_4_Transports._4_3_4_4_vieux_train import (
    TrainRegional,
)
from _4_Interface._4_3_Dessins._4_3_4_Transports._4_3_4_5_rails import Rails
from _4_Interface._4_3_Dessins._4_3_5_Gares._4_3_5_1_gare_campagne import GareCampagne
from _4_Interface._4_3_Dessins._4_3_5_Gares._4_3_5_2_gare_ancienne import GareAncienne
from _4_Interface._4_3_Dessins._4_3_5_Gares._4_3_5_3_gare_depart import (
    GareDepartArrivee,
)
from _4_Interface._4_3_Dessins._4_3_5_Gares._4_3_5_4_gare_moderne import GareModerne
from _4_Interface._4_3_Dessins._4_3_5_Gares._4_3_5_5_gare_brighton import (
    GareBalneaireBritannique,
)
from _4_Interface._4_3_Dessins._4_3_5_Gares._4_3_5_6_gare_montagne import GareMontagne
from _4_Interface._4_3_Dessins._4_3_6_Paysages._4_3_6_1_campagne import PaysageCampagne
from _4_Interface._4_3_Dessins._4_3_6_Paysages._4_3_6_2_foret import PaysageForet
from _4_Interface._4_3_Dessins._4_3_6_Paysages._4_3_6_3_montagnes_neige import (
    PaysageMontagneEnneigee,
)
from _4_Interface._4_3_Dessins._4_3_6_Paysages._4_3_6_4_paysage_maritime import (
    PaysageMaritime,
)

# 1 -- Génération des gares et paysages ---------------------------------------


### Paysages ------------------------------------------------------------------


# Plus le poids est élevé, plus le paysage revient souvent.
PAYSAGES_DISPONIBLES = {
    "campagne": {
        "poids": 1.0,
        "fabrique": lambda graine: PaysageCampagne(graine=graine),
    },
    "foret": {
        "poids": 1.0,
        "fabrique": lambda graine: PaysageForet(graine=graine),
    },
    "montagnes": {
        "poids": 1.0,
        "fabrique": lambda graine: PaysageMontagneEnneigee(
            graine=graine, avec_brume=True
        ),
    },
    "maritime": {
        "poids": 1.0,
        "fabrique": lambda graine: PaysageMaritime(graine=graine),
    },
}


### Gares ---------------------------------------------------------------------


# `paysages` : décors avec lesquels la gare s'accorde.
# Le poids ne joue qu'entre les gares possibles à un endroit donné.
GARES_DISPONIBLES = {
    "campagne": {
        "poids": 3.0,
        "paysages": ("campagne", "foret"),
        "classe": GareCampagne,
        "options": lambda rng: {
            "avec_maison": rng.random() < 0.7,
            "maison_a_gauche": rng.choice((True, False)),
        },
    },
    "montagne": {
        "poids": 3.0,
        "paysages": ("montagnes",),
        "classe": GareMontagne,
        "options": lambda rng: {"avec_neige": True},
    },
    "maritime": {
        "poids": 3.0,
        "paysages": ("maritime",),
        "classe": GareBalneaireBritannique,
        "options": lambda rng: {},
    },
    "ancienne": {
        "poids": 1.0,
        "paysages": tuple(PAYSAGES_DISPONIBLES),
        "classe": GareAncienne,
        "options": lambda rng: {},
    },
    "moderne": {
        "poids": 1.0,
        "paysages": tuple(PAYSAGES_DISPONIBLES),
        "classe": GareModerne,
        "options": lambda rng: {},
    },
}


### Voyage --------------------------------------------------------------------


def _tirer(rng: random.Random, choix: dict) -> str:
    """Tire un des noms de `choix` en tenant compte des poids."""
    return rng.choices(list(choix), [c["poids"] for c in choix.values()])[0]


def generer_voyage(n: int, graine: int | None = None) -> tuple[list, list]:
    """
    Tire ensemble les `n + 1` gares et les `n` paysages du voyage.

    Organisation :
        - gares[0] et gares[n] : gares de départ et d'arrivée ;
        - paysages[i] : décor entre gares[i] et gares[i + 1].

    Une petite gare laisse voir le décor : elle s'accorde avec lui et le
    conserve (le même objet paysage est repris). Une grande gare le cache
    (`masque_paysage`) : le décor change derrière elle, et elle s'accorde avec
    celui d'avant ou celui d'après.

    Sans `graine`, le tirage est différent à chaque appel.
    """
    rng = random.Random(graine)

    def creer_paysage(nom: str):
        return PAYSAGES_DISPONIBLES[nom]["fabrique"](rng.randrange(1_000_000))

    decor = _tirer(rng, PAYSAGES_DISPONIBLES)
    gares = [GareDepartArrivee(sens=1)]
    paysages = [creer_paysage(decor)]

    for _ in range(n - 1):

        # Décor suivant, si la gare tirée permet d'en changer
        suivant = _tirer(
            rng, {nom: p for nom, p in PAYSAGES_DISPONIBLES.items() if nom != decor}
        )
        possibles = {
            nom: gare
            for nom, gare in GARES_DISPONIBLES.items()
            if decor in gare["paysages"]
            or (gare["classe"].masque_paysage and suivant in gare["paysages"])
        }
        gare = possibles[_tirer(rng, possibles)]
        gares.append(gare["classe"](**gare["options"](rng)))

        if gare["classe"].masque_paysage:
            decor = suivant
            paysages.append(creer_paysage(decor))
        else:
            paysages.append(paysages[-1])

    gares.append(GareDepartArrivee(sens=-1))

    return gares, paysages


def _preparer_en_entier(
    paysage, rect_scene: QRectF, y_rail: float, ratio: float
) -> None:
    """Peint tous les plans d'un paysage qui n'est pas encore affiché."""
    while not paysage.preparer(rect_scene=rect_scene, y_rail=y_rail, ratio=ratio):
        pass


def _peindre_image(
    zone: QRectF, ratio: float, police: QFont, dessin: Callable[[QPainter], None]
) -> tuple[QPointF, QImage]:
    """
    Peint `zone` sur une image transparente, calée sur les pixels de l'écran.

    Renvoie aussi l'emplacement du coin supérieur gauche de l'image.
    """
    gauche = math.floor(zone.left() * ratio) / ratio
    haut = math.floor(zone.top() * ratio) / ratio

    image = QImage(
        math.ceil((zone.right() - gauche) * ratio),
        math.ceil((zone.bottom() - haut) * ratio),
        QImage.Format.Format_ARGB32_Premultiplied,
    )
    image.setDevicePixelRatio(ratio)
    image.fill(0)

    painter = QPainter(image)
    painter.setFont(police)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.translate(-gauche, -haut)
    dessin(painter)
    painter.end()

    return QPointF(gauche, haut), image


# 2 -- Classe d'animation ------------------------------------------------------


class AnimationTrainPublication(QWidget):
    """
    Animation affichée pendant la publication des cartes.

    Déroulement
    -----------
    Au lancement, le train attend au feu rouge de la gare de départ, puis s'en
    va. Ensuite, chaque appel à :

        recevoir_signal(i, nom_pays)

    fait venir la gare du pays `i`. Si les signaux arrivent trop vite, les
    gares intermédiaires sont traversées sans arrêt et le train accélère pour
    rattraper son retard.

    La gare `n` est la gare d'arrivée : le train s'y arrête toujours. Le
    message de fin et le bouton de retour apparaissent quand le train est à
    quai et que `terminer()` a été appelée. Un clic sur ce bouton émet `fini`.

    Si les cartes sont toutes créées alors que le train est encore loin, il se
    presse : il ne traverse plus qu'une gare avant celle d'arrivée.

    Elle se pilote exactement comme `ProgressionCreationLocale` : `demarrer`,
    `recevoir_signal`, `terminer`, `arreter` et le signal `fini`.

    Mouvement
    ---------
    Une seule grandeur fait avancer la scène : `distance_parcourue`. Une gare
    est posée à une distance donnée de la voie, `_distance_gare`. Elle avance
    donc toujours exactement comme les rails et le bord de voie, y compris
    pendant un freinage.

    États successifs (`_etat`) :
        - "arret"    : le train est immobile, à quai ;
        - "depart"   : il quitte la gare ;
        - "trajet"   : aucune gare n'est visible ;
        - "approche" : une gare arrive par la droite ;
        - "termine"  : tout est fini, la scène reste affichée et se fige dès
          que la vapeur s'est dissipée.
    """

    fini = pyqtSignal()

    # Vitesses, en pixels et en secondes
    ACCELERATION = 130.0
    FREINAGE = 120.0
    RATTRAPAGE_PAR_SIGNAL = 0.30
    RATTRAPAGE_MAX = 2.2

    # Train pressé, une fois les cartes créées : part de la fenêtre parcourue en
    # une seconde, et durée pour atteindre cette vitesse
    VITESSE_FIN = 0.9
    ELAN_FIN = 1.8

    # Durées, en secondes
    ATTENTE_DEPART = 2.3
    ATTENTE_GARE = 0.55
    ATTENTE_FIN = 0.40
    DUREE_FEU_VERT = 0.75

    # Densité de la vapeur dans une gare traversée sans arrêt, de 0 à 1
    VAPEUR_EN_GARE = 0.25

    # Débord autour d'une gare : elle entre et sort entièrement hors de l'écran.
    MARGE_GARE = 20.0

    # Dimensions de référence, mises à la même échelle que le train
    HAUTEUR_TRAIN = 140.0
    HAUTEUR_VOIE = 82.0
    ESPACEMENT_TRAVERSES = 45.0

    INTERVALLE_IMAGES = 16  # en millisecondes

    def __init__(
        self,
        n: int,
        parent=None,
        vitesse: float = 300.0,
        avec_motrice: bool = True,
        delai_arret: float = 2.0,
        message_fin: str = "Toutes les cartes ont été ajoutées",
        texte_retour: str = "Revenir aux paramètres de carte",
    ):
        super().__init__(parent)

        self.n = max(1, int(n))
        self.message_fin = message_fin

        # Le train s'arrête en gare si les signaux sont espacés d'au moins
        # `delai_arret` secondes.
        self.delai_arret = max(0.0, float(delai_arret))

        self.definir_vitesse(vitesse)

        # ------------------------------------------------------------------
        # Éléments de la scène
        # ------------------------------------------------------------------

        self.train = TrainRegional(
            avec_motrice=avec_motrice,
            nb_fenetres_wagon=4,
            couleur_caisse="#7A2032",
            couleur_bandeau="#E6DDCF",
            couleur_toit="#58636B",
            couleur_bas="#2A3035",
            couleur_bois="#8A6445",
            couleur_filet="#C9A86A",
        )

        self.rails = Rails(
            couleur_rail="#515A60",
            couleur_traverse="#70513A",
            couleur_ballast="#A6A7A3",
            ballast=True,
            boulons=True,
            texture_bois=True,
        )

        self.gares, self.paysages = generer_voyage(self.n)

        # Éléments fixes déjà peints : nom -> (clé, coin, image)
        self._couches = {}

        # Gares déjà peintes : gare -> (scène, décor, premier plan)
        self._decors_gares = {}

        # Préparation de la suite du voyage, en arrière-plan
        self._fil_preparation = None
        self._en_preparation = None  # gare ou paysage confié au fil
        self._cle_preparation = None  # dernier paysage confié au fil

        self._initialiser_voyage()

        # ------------------------------------------------------------------
        # Affichage
        # ------------------------------------------------------------------

        self.setMinimumHeight(160)

        # Le paysage couvre toute la scène : inutile d'effacer le fond.
        self.setAttribute(Qt.WidgetAttribute.WA_OpaquePaintEvent, True)

        self.bouton_retour = QPushButton(texte_retour, self)
        self.bouton_retour.setStyleSheet("""
            QPushButton {
                background-color: rgba(232, 222, 204, 235);
                color: #353B3E;

                border: 2px solid #647076;
                border-radius: 7px;

                padding: 8px 18px;

                font-weight: 600;
            }

            QPushButton:hover {
                background-color: rgba(244, 238, 226, 245);
                border-color: #495257;
            }

            QPushButton:pressed {
                background-color: rgba(210, 200, 182, 245);
            }
        """)
        self.bouton_retour.setVisible(False)
        self.bouton_retour.setCursor(Qt.CursorShape.PointingHandCursor)
        self.bouton_retour.clicked.connect(self.fini)

        # ------------------------------------------------------------------
        # Horloge : 60 images par seconde
        # ------------------------------------------------------------------

        self._instant = time.perf_counter()

        self._timer = QTimer(self)
        self._timer.setTimerType(Qt.TimerType.PreciseTimer)
        self._timer.setInterval(self.INTERVALLE_IMAGES)
        self._timer.timeout.connect(self._actualiser_animation)

    def _initialiser_voyage(self) -> None:
        """Place le train à l'arrêt dans la gare de départ."""

        self.vitesse_courante = 0.0
        self.distance_parcourue = 0.0

        # Signaux en attente : (i, nom_pays, signal_rapide)
        self._file_signaux = deque()
        self._dernier_signal = -math.inf
        self._publication_terminee = False
        self._presse = False

        # Dernière gare rencontrée ; `_gare` vaut None entre deux gares.
        self._i_actuel = 0
        self._nom_pays_actuel = None
        self._gare = self.gares[0]

        # Distance à laquelle le train est centré dans la gare
        self._distance_gare = 0.0

        self._sans_arret = False
        self._freinage = self.FREINAGE
        self._ouverture_barriere = 0.0

        self._paysage_courant = self.paysages[0]
        self._paysage_suivant = None

        self.train.panache.vider()

        self._changer_etat("arret")
        self._definir_feu("rouge")

    # --------------------------------------------------------------------------
    # Contrôle de l'animation
    # --------------------------------------------------------------------------

    def demarrer(self) -> None:
        """Démarre ou reprend l'animation."""

        # Une animation terminée reste volontairement figée.
        if self._etat == "termine" or self._timer.isActive():
            return

        self._instant = time.perf_counter()
        self._timer.start()

    def arreter(self) -> None:
        """Met l'animation en pause."""

        self._timer.stop()

    def reinitialiser(self) -> None:
        """Replace complètement l'animation dans sa gare de départ."""

        if self._fil_preparation is not None:
            self._fil_preparation.join()

        for paysage in self.paysages:
            paysage.liberer()

        self._cle_preparation = None
        self._decors_gares.clear()
        self._initialiser_voyage()

        self.bouton_retour.setVisible(False)
        self.demarrer()
        self.update()

    def montrer_en_route(self, duree: float = 3.0) -> None:
        """
        Place le train en pleine campagne, pour un aperçu : aucune gare ne viendra.

        duree : temps joué d'un coup, pour que le panache de vapeur soit formé.
        """

        # Le voyage est au bout : il n'y a plus rien à préparer en arrière-plan.
        self._i_actuel = self.n
        self._quitter_gare()

        self.vitesse_courante = self._vitesse_visee()
        for _ in range(round(duree * 60)):
            self._avancer(1 / 60)
        self.update()

    def definir_vitesse(self, vitesse: float) -> None:
        """Modifie la vitesse de croisière, en pixels par seconde."""

        self.vitesse = max(0.0, float(vitesse))

    # --------------------------------------------------------------------------
    # Réception des signaux
    # --------------------------------------------------------------------------

    def recevoir_signal(self, i: int, nom_pays: str) -> None:
        """
        Signale que la création de la carte `i` commence.

        `i` doit être compris entre 1 et `n`.
        """
        if not 1 <= i <= self.n:
            return

        maintenant = time.monotonic()
        rapide = maintenant - self._dernier_signal < self.delai_arret
        self._dernier_signal = maintenant

        self._file_signaux.append((i, nom_pays, rapide))

        if self._etat == "trajet":
            self._demarrer_gare_suivante()

        # Une gare intermédiaire est déjà là : le train est donc en retard.
        elif 0 < self._i_actuel < self.n:

            if self._etat == "approche":
                self._sans_arret = True
                self._definir_feu("vert")

            elif self._etat == "arret":
                self._temps_etat = max(self._temps_etat, self.ATTENTE_GARE)

    def terminer(self) -> None:
        """
        Signale que toutes les cartes sont créées.

        Un train encore en route se presse : des gares en attente, il ne garde
        que la prochaine, qui s'accorde avec le paysage, et celle d'arrivée.
        """
        self._publication_terminee = True

        if self._i_actuel < self.n:
            self._presse = True

        if len(self._file_signaux) > 2:
            self._file_signaux = deque((self._file_signaux[0], self._file_signaux[-1]))

    # --------------------------------------------------------------------------
    # Déroulement du voyage
    # --------------------------------------------------------------------------

    def _changer_etat(self, etat: str) -> None:
        """Passe à un nouvel état et remet son chronomètre à zéro."""

        self._etat = etat
        self._temps_etat = 0.0

    def _definir_feu(self, couleur: str) -> None:
        """Modifie le feu de la gare présente, si elle en possède un."""

        if hasattr(self._gare, "etat_feu"):
            self._gare.etat_feu = couleur

    def _demarrer_gare_suivante(self) -> None:
        """Pose la gare du prochain signal juste après le bord droit."""

        i, nom_pays, rapide = self._file_signaux.popleft()

        self._i_actuel = i
        self._nom_pays_actuel = nom_pays
        self._gare = self.gares[i]

        reste = self.width() + self.MARGE_GARE - self._x_arret()
        self._distance_gare = self.distance_parcourue + reste

        # La gare d'arrivée n'est jamais traversée.
        self._sans_arret = i < self.n and (rapide or len(self._file_signaux) > 0)

        # Un train lancé très vite freine plus fort, mais toujours en douceur.
        vitesse = self._vitesse_visee() if self._presse else self.vitesse_courante
        self._freinage = max(self.FREINAGE, vitesse**2 / (2 * reste))

        self._ouverture_barriere = 0.0
        self._definir_feu("vert" if self._sans_arret else "rouge")

        # Le décor change derrière la gare, sauf si elle ne le cache pas.
        if i < self.n and self.paysages[i] is not self._paysage_courant:
            self._paysage_suivant = self.paysages[i]

        self._changer_etat("approche")

    def _quitter_gare(self) -> None:
        """Retire la gare sortie de l'écran et appelle éventuellement la suivante."""

        if self._paysage_suivant is not None:
            self._paysage_courant.liberer()
            self._paysage_courant = self._paysage_suivant
            self._paysage_suivant = None

        self._decors_gares.pop(self._gare, None)
        self._gare = None
        self._changer_etat("trajet")

        if self._file_signaux:
            self._demarrer_gare_suivante()

    def _afficher_fin(self) -> None:
        """Affiche le message de fin et propose de revenir aux paramètres."""

        self._changer_etat("termine")

        self.bouton_retour.setVisible(True)
        self._positionner_bouton_retour()
        self.update()

    # --------------------------------------------------------------------------
    # Mouvement
    # --------------------------------------------------------------------------

    def _actualiser_animation(self) -> None:
        """Appelée par l'horloge : met à jour puis redessine la scène."""

        maintenant = time.perf_counter()
        dt = min(maintenant - self._instant, 0.050)
        self._instant = maintenant

        self._avancer(dt)
        self.update()

        if self._etat == "termine" and not self.train.panache.visible:
            self._timer.stop()

    def _avancer(self, dt: float) -> None:
        """Fait avancer le voyage de `dt` secondes."""

        self._actualiser_vitesse(dt)
        self.distance_parcourue += self.vitesse_courante * dt
        self._temps_etat += dt

        tours = self.vitesse_courante * dt / self._circonference_roues()
        self.train.animer_vapeur(dt, tours, limite=self._limite_vapeur())

        if self._etat == "approche":
            self._avancer_approche()

        elif self._etat == "arret":
            self._avancer_arret()

        elif self._etat == "depart":

            if self._x_gare() + self._largeur_gare() < -self.MARGE_GARE:
                self._quitter_gare()

    def _limite_vapeur(self) -> float:
        """Densité maximale du panache de vapeur, de 0 à 1."""

        if self._etat == "termine":
            return 0.0

        # Gare traversée sans arrêt : le nom du pays doit rester lisible.
        if self._gare is not None and self._sans_arret:
            return self.VAPEUR_EN_GARE

        return 1.0

    def _vitesse_visee(self) -> float:
        """Vitesse que le train cherche à atteindre, hors freinage."""

        if self._presse:
            return max(
                self.vitesse * self.RATTRAPAGE_MAX, self.width() * self.VITESSE_FIN
            )

        # Plus il y a de signaux en attente, plus le train se dépêche.
        return self.vitesse * min(
            self.RATTRAPAGE_MAX,
            1.0 + self.RATTRAPAGE_PAR_SIGNAL * len(self._file_signaux),
        )

    def _actualiser_vitesse(self, dt: float) -> None:
        """Rapproche la vitesse de sa cible, en accélérant ou en freinant."""

        if self._etat in ("arret", "termine"):
            self.vitesse_courante = 0.0
            return

        cible = self._vitesse_visee()
        acceleration = cible / self.ELAN_FIN if self._presse else self.ACCELERATION
        ecart = cible - self.vitesse_courante
        self.vitesse_courante += max(-self.FREINAGE * dt, min(acceleration * dt, ecart))

        # Vitesse à ne pas dépasser pour s'arrêter pile à quai. Le second terme
        # adoucit les derniers mètres.
        if self._etat == "approche" and not self._sans_arret:
            reste = max(0.0, self._distance_gare - self.distance_parcourue)
            self.vitesse_courante = min(
                self.vitesse_courante,
                math.sqrt(2 * self._freinage * reste),
                4.0 * reste,
            )

    def _avancer_approche(self) -> None:
        """Le train rejoint la gare : il s'y arrête ou la traverse."""

        reste = self._distance_gare - self.distance_parcourue

        if self._sans_arret:

            # La barrière se lève à temps devant le train.
            ouverture = (0.50 - reste / max(1, self.width())) / 0.35
            self._ouverture_barriere = max(
                self._ouverture_barriere, min(1.0, ouverture)
            )

            if reste <= 0:
                self._changer_etat("depart")

        elif reste <= 0.5:
            self.distance_parcourue = self._distance_gare
            self.vitesse_courante = 0.0
            self._changer_etat("arret")

    def _avancer_arret(self) -> None:
        """Attente à quai, puis feu vert et ouverture de la barrière."""

        # Gare d'arrivée : la dernière carte peut encore être en cours.
        if self._i_actuel == self.n:

            if self._publication_terminee and self._temps_etat >= self.ATTENTE_FIN:
                self._afficher_fin()

            return

        attente = self.ATTENTE_DEPART if self._i_actuel == 0 else self.ATTENTE_GARE

        if self._temps_etat < attente:
            return

        self._definir_feu("vert")
        self._ouverture_barriere = min(
            1.0, (self._temps_etat - attente) / self.DUREE_FEU_VERT
        )

        if self._ouverture_barriere >= 1.0:
            self._changer_etat("depart")

    # --------------------------------------------------------------------------
    # Préparation de la suite du voyage
    # --------------------------------------------------------------------------

    def _preparer_suite(self) -> None:
        """
        Peint en arrière-plan ce qui va bientôt apparaître.

        La prochaine gare passe d'abord, puis le prochain paysage. Le fil ne
        touche qu'à ce qui est encore caché, jamais à la fenêtre.
        """
        if self._fil_preparation is not None and self._fil_preparation.is_alive():
            return

        # Un train pressé saute des gares : seules ses vraies étapes comptent.
        if self._presse:
            etapes = [i for i, *_ in self._file_signaux]
        else:
            etapes = range(self._i_actuel + 1, self.n + 1)

        if etapes:
            gare = self.gares[etapes[0]]

            if not self._decor_pret(gare):
                self._confier_au_fil(
                    gare,
                    self._peindre_decor_gare,
                    gare,
                    self._scene_gare(gare),
                    self.font(),
                )
                return

        paysage = next(
            (
                self.paysages[i]
                for i in (self._i_actuel, *etapes)
                if i < self.n and self.paysages[i] is not self._paysage_courant
            ),
            None,
        )
        scene = (
            self._rect_scene(),
            self.rails.y_roulement(self._rect_rails()),
            self.devicePixelRatioF(),
        )

        if paysage is None or self._cle_preparation == (paysage, *scene):
            return

        self._cle_preparation = (paysage, *scene)
        self._confier_au_fil(paysage, _preparer_en_entier, paysage, *scene)

    def _confier_au_fil(self, element, travail: Callable, *arguments) -> None:
        """Lance le travail qui prépare `element`, une gare ou un paysage."""

        self._en_preparation = element
        self._fil_preparation = threading.Thread(target=travail, args=arguments)
        self._fil_preparation.start()

    def _attendre_preparation(self, element) -> None:
        """Laisse finir le fil s'il prépare encore un élément à afficher."""

        if self._en_preparation is element:
            self._fil_preparation.join()

    def _scene_gare(self, gare) -> tuple[QRectF, float, float]:
        """Rectangle de la gare, altitude du rail et ratio de l'écran."""

        return (
            QRectF(0.0, 0.0, self._largeur_gare(gare), self.height()),
            self.rails.y_roulement(self._rect_rails()),
            self.devicePixelRatioF(),
        )

    def _decor_pret(self, gare) -> bool:
        """Indique si le décor de la gare est déjà peint à la bonne taille."""

        return self._decors_gares.get(gare, (None,))[0] == self._scene_gare(gare)

    def _peindre_decor_gare(
        self, gare, scene: tuple[QRectF, float, float], police: QFont
    ) -> None:
        """Peint et conserve le décor d'une gare, puis son premier plan au repos."""

        rect, y_rail, ratio = scene
        zone = rect.adjusted(-self.MARGE_GARE, 0.0, self.MARGE_GARE, 0.0)

        self._decors_gares[gare] = (
            scene,
            _peindre_image(
                zone, ratio, police, lambda p: gare.peindre_decor(p, rect, y_rail)
            ),
            _peindre_image(
                zone,
                ratio,
                police,
                lambda p: gare.peindre_avant(painter=p, rect=rect, y_rail=y_rail),
            ),
        )

    def _images_gare(self, gare) -> tuple[tuple, tuple]:
        """Décor et premier plan d'une gare : (coin, image) pour chacun."""

        self._attendre_preparation(gare)
        if not self._decor_pret(gare):
            self._peindre_decor_gare(gare, self._scene_gare(gare), self.font())

        return self._decors_gares[gare][1:]

    # --------------------------------------------------------------------------
    # Géométrie
    # --------------------------------------------------------------------------

    def _au_pixel(self, x: float) -> float:
        """Arrondit au pixel de l'écran, comme le font les plans du paysage."""

        ratio = self.devicePixelRatioF()
        return round(x * ratio) / ratio

    def _rect_scene(self) -> QRectF:
        """Zone complète de la scène."""

        return QRectF(0.0, 0.0, self.width(), self.height())

    def _echelle_train(self) -> float:
        """Agrandissement du train et de la voie."""

        return min(
            self.width() * 0.62 / self.train.largeur_recommandee(),
            self.height() * 0.62 / self.HAUTEUR_TRAIN,
        )

    def _rect_rails(self) -> QRectF:
        """Zone réservée à la voie ferrée."""

        return QRectF(
            0.0,
            self.height() * 0.68,
            self.width(),
            min(self.HAUTEUR_VOIE * self._echelle_train(), self.height() * 0.32),
        )

    def _rect_train(self) -> QRectF:
        """Positionne le train sur les rails."""

        echelle = self._echelle_train()
        largeur = self.train.largeur_recommandee() * echelle
        hauteur = self.HAUTEUR_TRAIN * echelle

        y_rail = self.rails.y_roulement(self._rect_rails())

        return QRectF(
            self.width() * 0.44 - largeur / 2,
            y_rail - hauteur * 0.97,
            largeur,
            hauteur,
        )

    def _largeur_gare(self, gare=None) -> float:
        """
        Largeur d'une gare (par défaut, la présente), plus longue que le train.

        La gare d'arrivée se poursuit jusqu'au bord droit : la voie s'y termine.
        """
        gare = gare or self._gare
        rect_train = self._rect_train()

        if gare is self.gares[-1]:
            return 2 * (self.width() - rect_train.center().x())

        return min(
            self.width() * 0.88,
            max(
                gare.largeur_recommandee(self.height()),
                rect_train.width() + self.width() * 0.08,
            ),
        )

    def _x_arret(self) -> float:
        """Abscisse de la gare quand le train est centré à quai."""

        return self._rect_train().center().x() - self._largeur_gare() / 2

    def _x_gare(self) -> float:
        """
        Abscisse actuelle de la gare.

        Les arrondis sont ceux du bord de voie : les deux restent solidaires
        au pixel près.
        """
        return (
            self._au_pixel(self._x_arret())
            + self._au_pixel(self._distance_gare)
            - self._au_pixel(self.distance_parcourue)
        )

    def _positionner_bouton_retour(self) -> None:
        """Positionne le bouton de retour dans la scène finale."""

        largeur = max(
            self.bouton_retour.sizeHint().width(),
            min(300, int(self.width() * 0.34)),
        )

        self.bouton_retour.setGeometry(
            (self.width() - largeur) // 2,
            int(self.height() * 0.82),
            largeur,
            42,
        )

    # --------------------------------------------------------------------------
    # Dessin
    # --------------------------------------------------------------------------

    def _peindre_couche(
        self,
        painter: QPainter,
        nom: str,
        cle: tuple,
        zone: QRectF,
        x: float,
        dessin: Callable[[QPainter], None],
    ) -> None:
        """
        Affiche un élément dont l'aspect change rarement.

        `dessin` peint `zone` une seule fois sur une image. Celle-ci est ensuite
        simplement posée, décalée de `x`, tant que `cle` reste identique.
        """
        ratio = self.devicePixelRatioF()
        cle = (*cle, zone, ratio)

        if self._couches.get(nom, (None,))[0] != cle:
            coin, image = _peindre_image(zone, ratio, self.font(), dessin)
            self._couches[nom] = (cle, coin, image)

        _, coin, image = self._couches[nom]
        self._poser_image(painter, coin, image, x)

    def _poser_image(
        self, painter: QPainter, coin: QPointF, image: QImage, x: float
    ) -> None:
        """
        Pose une image de `_peindre_image`, décalée de `x`, pixel pour pixel.

        Annuler l'échelle de l'écran évite à Qt un redimensionnement inutile,
        deux fois plus lent.
        """
        ratio = self.devicePixelRatioF()

        painter.save()
        painter.scale(1 / ratio, 1 / ratio)
        painter.drawImage(
            QRectF(
                (x + coin.x()) * ratio, coin.y() * ratio, image.width(), image.height()
            ),
            image,
        )
        painter.restore()

    def _peindre_paysages(self, painter: QPainter, y_rail: float) -> None:
        """
        Dessine le paysage courant et, derrière une gare, le suivant.

        Les deux décors se rejoignent au centre de la gare, qui est opaque :
        l'ancien est visible à sa gauche et le nouveau à sa droite.
        """
        rect_scene = self._rect_scene()
        limite = rect_scene.width()

        if self._paysage_suivant is not None:
            centre = self._x_gare() + self._largeur_gare() / 2
            limite = max(0.0, min(limite, float(round(centre))))

        for paysage, debut, fin in (
            (self._paysage_courant, 0.0, limite),
            (self._paysage_suivant, limite, rect_scene.width()),
        ):
            if fin <= debut:
                continue

            self._attendre_preparation(paysage)

            painter.save()
            painter.setClipRect(QRectF(debut, 0.0, fin - debut, rect_scene.height()))
            paysage.peindre(
                painter=painter,
                rect_scene=rect_scene,
                y_rail=y_rail,
                distance=self.distance_parcourue,
            )
            painter.restore()

    def _peindre_rails(self, painter: QPainter) -> None:
        """Dessine la voie ferrée, dont le motif se répète."""

        self.rails.espacement_traverses = self._au_pixel(
            self.ESPACEMENT_TRAVERSES * self._echelle_train()
        )
        periode = self.rails.periode

        zone = self._rect_rails().adjusted(0.0, 0.0, periode, 0.0)

        self._peindre_couche(
            painter,
            nom="rails",
            cle=(),
            zone=zone,
            x=-(self._au_pixel(self.distance_parcourue) % periode),
            dessin=lambda p: self.rails.peindre(p, zone, decalage=0.0),
        )

    def _peindre_gare(self, painter: QPainter, y_rail: float, avant: bool) -> None:
        """Dessine la partie de la gare située derrière ou devant le train."""

        gare = self._gare
        rect = QRectF(0.0, 0.0, self._largeur_gare(), self.height())

        if avant:

            # Seule une barrière qui bouge oblige à repeindre le premier plan.
            message = self.message_fin if self._etat == "termine" else None
            ouverture = self._ouverture_barriere if hasattr(gare, "barriere") else 0.0
            aspect = (ouverture, message)

            if ouverture == 0 and message is None:
                _, (coin, image) = self._images_gare(gare)
                self._poser_image(painter, coin, image, self._x_gare())
                return

            dessin = lambda p: gare.peindre_avant(
                painter=p,
                rect=rect,
                y_rail=y_rail,
                ouverture_barriere=ouverture,
                message_final=message,
            )

        else:

            # La gare de départ n'affiche ni nom, ni progression.
            depart = self._i_actuel == 0
            aspect = (getattr(gare, "etat_feu", None),)

            textes = {
                "nom_pays": self._nom_pays_actuel,
                "i": None if depart else self._i_actuel,
                "n": None if depart else self.n,
            }

            def dessin(p: QPainter) -> None:

                # Le nom et le feu se posent sur le décor déjà prêt.
                (coin, image), _ = self._images_gare(gare)
                p.drawImage(coin, image)
                gare.peindre_signaletique(painter=p, rect=rect, y_rail=y_rail, **textes)

        self._peindre_couche(
            painter,
            nom="gare avant" if avant else "gare arrière",
            cle=(gare, *aspect),
            zone=rect.adjusted(-self.MARGE_GARE, 0.0, self.MARGE_GARE, 0.0),
            x=self._x_gare(),
            dessin=dessin,
        )

    def _circonference_roues(self) -> float:
        """Chemin parcouru par le train en un tour des roues de la voiture."""

        return max(1.0, 2 * math.pi * self._rect_train().height() * 0.11)

    def _rotation_roues(self) -> tuple[float, float]:
        """Tours de roue depuis le départ, et tours entre deux images."""

        circonference = self._circonference_roues()
        avance = self.vitesse_courante * self.INTERVALLE_IMAGES / 1000

        return self.distance_parcourue / circonference, avance / circonference

    def resizeEvent(self, event) -> None:

        super().resizeEvent(event)
        self._positionner_bouton_retour()

    def paintEvent(self, event) -> None:

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        rect_train = self._rect_train()
        y_rail = self.rails.y_roulement(self._rect_rails())

        self._peindre_paysages(painter, y_rail)

        if self._gare is not None:
            self._peindre_gare(painter, y_rail, avant=False)

        self._peindre_rails(painter)

        self.train.peindre_vapeur(painter, rect_train)

        phase_roues, tours_par_image = self._rotation_roues()
        self.train.peindre_roues(painter, rect_train, phase_roues, tours_par_image)
        self._peindre_couche(
            painter,
            nom="caisse du train",
            cle=(rect_train,),
            zone=rect_train.adjusted(-10.0, -10.0, 10.0, 10.0),
            x=0.0,
            dessin=lambda p: self.train.peindre_caisse(p, rect_train),
        )
        self.train.peindre_bielles(painter, rect_train, phase_roues)

        if self._gare is not None:
            self._peindre_gare(painter, y_rail, avant=True)

        painter.end()

        # Une fois l'image finie, le fil peut prendre de l'avance.
        self._preparer_suite()
