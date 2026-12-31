################################################################################
# Projet de cartes de voyage                                                   #
# _0_Utilitaires                                                               #
# 0.21 – Valeur animée d'un widget                                             #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QEasingCurve, QElapsedTimer, Qt, QTimer
from PyQt6.QtWidgets import QWidget

# 1 -- Mouvement ---------------------------------------------------------------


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

        self.temps += min(self._chrono.restart(), self.PAS_MAX)
        part = self._courbe.valueForProgress(min(1.0, self.temps / self.duree))
        self.valeur = self.depart + (self.cible - self.depart) * part
        if self.temps >= self.duree:
            self.valeur = self.cible
            self.stop()
        self.widget.update()
