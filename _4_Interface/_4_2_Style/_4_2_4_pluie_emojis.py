################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_2_Style                                                      #
# 4.2.4 – Script de création de la classe de pluie d'émojis                    #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import random

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QBrush, QColor, QFont
from PyQt6.QtWidgets import QGraphicsScene, QGraphicsTextItem, QGraphicsView

# 1 -- Création de la classe ---------------------------------------------------


class EmojiTombant(QGraphicsTextItem):
    """Emoji animé avec une chute verticale et un vent horizontal aléatoires."""

    def __init__(self, emoji, force_vent_globale=1.0):
        """Initialise le texte et tire les deux vitesses de déplacement."""

        super().__init__(emoji)
        self.setFont(QFont("Arial", 16))
        self.vitesse_chute = random.uniform(1, 3)
        self.vitesse_vent = (
            random.uniform(-0.6, 0.6) + force_vent_globale
        ) * random.choice([-1, 1])

    def avancer(self) -> None:
        """Applique en une fois la chute verticale et le déplacement horizontal."""

        self.setPos(
            self.x() + self.vitesse_vent,
            self.y() + self.vitesse_chute,
        )


class VuePluieEmojis(QGraphicsView):
    """Vue transparente et non interactive affichant une pluie d'emojis.

    Deux timers gèrent séparément la création et l'avancement des emojis.
    """

    Y_DEPART = -20
    INTERVALLE_CREATION_INITIAL_MS = 100
    INTERVALLE_CREATION_REPRISE_MS = 500

    def __init__(
        self,
        constantes,
        duree_ms,
        intervalle_timer_ms,
        force_vent_globale=1.0,
        parent=None,
    ):
        """Configure la scène, la transparence et les timers de l'animation."""

        super().__init__(parent)
        self.scene = QGraphicsScene(self)
        self.setScene(self.scene)
        self.constantes = constantes
        self.liste_emojis = self.constantes.dict_themes_temporaires.get(
            "pluie_emojis", []
        )
        self.emojis_tombants = []
        self.duree_ms = duree_ms
        self.force_vent_globale = force_vent_globale
        self.parent = parent
        self.intervalle_timer = intervalle_timer_ms  # millisecondes

        # Configuration pour la transparence et la non-interaction
        self.scene.setBackgroundBrush(QBrush(QColor(0, 0, 0, 0)))  # Fond transparent
        self.setStyleSheet("background: transparent; border: none;")
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(
            Qt.WidgetAttribute.WA_TransparentForMouseEvents, True
        )  # Permet aux clics de traverser
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)

        # Initialise la taille
        self.mettre_a_jour_taille()

        # Timers
        self.timer_creation = QTimer(self)
        self.timer_creation.timeout.connect(self.creer_emoji)
        self.timer_creation.start(self.INTERVALLE_CREATION_INITIAL_MS)

        self.timer_animation = QTimer(self)
        self.timer_animation.timeout.connect(self.mettre_a_jour_emojis)
        self.timer_animation.start(self.intervalle_timer)

        QTimer.singleShot(self.duree_ms, self.arreter_creation)

    def mettre_a_jour_taille(self) -> None:
        """Aligne la scène et la vue sur les dimensions du widget parent."""

        parent = self.parent
        if parent is not None:
            largeur = parent.width()
            hauteur = parent.height()
            self.setSceneRect(0, 0, largeur, hauteur)
            self.setGeometry(0, 0, largeur, hauteur)

    def creer_emoji(self) -> None:
        """Crée un emoji au-dessus de la scène à une position aléatoire."""

        x = random.uniform(0, self.scene.width())
        emoji = random.choice(self.liste_emojis)
        emoji_tombant = EmojiTombant(emoji, self.force_vent_globale)
        emoji_tombant.setPos(x, self.Y_DEPART)
        self.scene.addItem(emoji_tombant)
        self.emojis_tombants.append(emoji_tombant)

    def mettre_a_jour_emojis(self) -> None:
        """Fait avancer les emoji et retire ceux qui ont quitté la scène."""

        hauteur_scene = self.scene.height()

        # Ne modifie la liste qu'après le parcours : pas de copie ni de
        # suppressions successives.
        restants = []
        for emoji in self.emojis_tombants:
            emoji.avancer()
            if emoji.y() > hauteur_scene:
                self.scene.removeItem(emoji)
            else:
                restants.append(emoji)

        # Conserve l'identité de la liste tout en gardant l'ordre des survivants.
        self.emojis_tombants[:] = restants

        if not self.emojis_tombants and not self.timer_creation.isActive():
            self.timer_animation.stop()

    def arreter_creation(self) -> None:
        """Arrête la création de nouveaux emojis."""
        self.timer_creation.stop()

    def demarrer(self) -> None:
        """Redémarre la création et l'animation."""
        self.timer_creation.start(self.INTERVALLE_CREATION_REPRISE_MS)
        self.timer_animation.start(self.intervalle_timer)

    def arreter(self) -> None:
        """Arrête les timers et supprime tous les emoji de la scène."""

        self.timer_creation.stop()
        self.timer_animation.stop()
        for emoji in self.emojis_tombants:
            self.scene.removeItem(emoji)
        self.emojis_tombants.clear()

    def resizeEvent(self, event) -> None:
        """Met à jour la taille si la fenêtre est redimensionnée."""
        self.mettre_a_jour_taille()
        super().resizeEvent(event)
