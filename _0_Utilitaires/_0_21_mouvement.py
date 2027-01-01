################################################################################
# Projet de cartes de voyage                                                   #
# _0_Utilitaires                                                               #
# 0.21 – Réactions des widgets dessinés : mouvement, survol et clavier         #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QEasingCurve, QElapsedTimer, Qt, QTimer
from PyQt6.QtWidgets import QWidget


# 1 -- Mouvement ---------------------------------------------------------------


# Plus petite échelle d'un dessin qui porte du texte : en dessous, Qt ne sait plus
# tracer les lettres et remplit le journal d'avertissements.
ECRASEMENT_MIN = 0.08


class Mouvement(QTimer):
    """
    Valeur qui rejoint sa cible en douceur, pour un widget qui la dessine.

    Une page longue à s'ouvrir retarde les images : le mouvement reprend alors là
    où il en était, au lieu de sauter à la fin.
    """

    INTERVALLE = 15  # en millisecondes
    PAS_MAX = 34  # plus grande avancée entre deux images, en millisecondes

    def __init__(self, widget: QWidget, duree: int):

        super().__init__(widget)
        self.widget = widget
        self.duree = duree
        self.valeur = self.depart = self.cible = 0.0
        self.temps = 0

        self._chrono = QElapsedTimer()
        self._courbe = QEasingCurve(QEasingCurve.Type.OutCubic)
        self.setTimerType(Qt.TimerType.PreciseTimer)
        self.setInterval(self.INTERVALLE)
        self.timeout.connect(self._avancer)

    def aller(self, cible: float):
        """Part vers la cible, depuis la position du moment."""

        if cible == self.cible:
            return
        self.depart, self.cible, self.temps = self.valeur, float(cible), 0

        # Un widget caché se place tout de suite : il n'y a rien à montrer.
        if self.widget.isVisible():
            self._chrono.start()
            self.start()
        else:
            self.stop()
            self.valeur = self.cible

    def _avancer(self):
        """Calcule la valeur du moment, et s'arrête une fois la cible atteinte."""

        self.temps += min(self._chrono.restart(), self.PAS_MAX)
        part = self._courbe.valueForProgress(min(1.0, self.temps / self.duree))
        self.valeur = self.depart + (self.cible - self.depart) * part
        if self.temps >= self.duree:
            self.valeur = self.cible
            self.stop()
        self.widget.update()


# 2 -- Survol ------------------------------------------------------------------


class Survolable:
    """
    À placer avant la classe Qt d'un widget qui s'éclaire sous la souris.

    ``self._survol.valeur`` va de 0 à 1 quand la souris arrive, puis revient.
    """

    DUREE_SURVOL = 160  # en millisecondes

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)
        self._survol = Mouvement(self, duree=self.DUREE_SURVOL)

    def enterEvent(self, event):
        """La souris arrive ; un bouton désactivé ne réagit pas."""

        self._survol.aller(self.isEnabled())
        super().enterEvent(event)

    def leaveEvent(self, event):
        """La souris repart."""

        self._survol.aller(0)
        super().leaveEvent(event)


# 3 -- Clavier -----------------------------------------------------------------


class RepereClavier:
    """
    À placer avant la classe Qt d'un widget qui montre où en est le clavier.

    Le repère ne s'affiche pas après un simple clic.
    """

    _au_clavier = False

    def focusInEvent(self, event):
        """Retient si l'on arrive par la touche Tabulation."""

        self._au_clavier = event.reason() in (
            Qt.FocusReason.TabFocusReason,
            Qt.FocusReason.BacktabFocusReason,
        )
        super().focusInEvent(event)

    def repere_visible(self) -> bool:
        """Dit s'il faut dessiner le repère."""

        return self.hasFocus() and self._au_clavier
