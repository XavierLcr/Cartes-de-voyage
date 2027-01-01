################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_param_profil                                #
# Paramètres du profil 1 – Interrupteur du thème clair ou sombre               #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtWidgets import QWidget
from PyQt6.QtCore import (
    Qt,
    QPropertyAnimation,
    QEasingCurve,
    pyqtProperty,
    QRectF,
    pyqtSignal,
)
from PyQt6.QtGui import QPainter, QColor
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_05_soleil_brillant import (
    _dessiner_soleil,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_06_lune_avec_phase import (
    _dessiner_lune,
    phase_lunaire,
)


# 1 -- Bouton Switch -----------------------------------------------------------


class InterrupteurTheme(QWidget):
    """Interrupteur entre le thème clair (soleil) et le thème sombre (lune)."""

    stateChanged = pyqtSignal(bool)

    def __init__(self, largeur: int = 74, hauteur: int = 36):
        super().__init__()
        self.setFixedSize(largeur, hauteur)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        self._checked = True
        self._anim_pos = 1.0

        self._animation = QPropertyAnimation(self, b"animPos")
        self._animation.setDuration(300)
        self._animation.setEasingCurve(QEasingCurve.Type.InOutQuad)

    # 1.1 -- API publique ------------------------------------------------------

    def set_position(self, checked: bool):
        """Change le thème, avec une animation."""

        if self._checked == checked:
            return

        self._checked = checked

        self._animation.stop()
        self._animation.setStartValue(self._anim_pos)
        self._animation.setEndValue(1.0 if checked else 0.0)
        self._animation.start()

        self.stateChanged.emit(checked)

    # 1.2 -- Propriété animée --------------------------------------------------

    def get_anim_pos(self):
        return self._anim_pos

    def set_anim_pos(self, value):
        self._anim_pos = value
        self.update()

    animPos = pyqtProperty(float, fget=get_anim_pos, fset=set_anim_pos)

    # 1.3 -- Évènements --------------------------------------------------------

    def mousePressEvent(self, event):
        self.set_position(checked=not self._checked)

    # 1.4 -- Dessin ------------------------------------------------------------

    def paintEvent(self, event):

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Fond
        painter.setPen(Qt.PenStyle.NoPen)

        painter.setBrush(
            QColor(255, 200, 0) if self._checked else QColor(120, 120, 120)
        )

        painter.drawRoundedRect(
            0,
            0,
            self.width(),
            self.height(),
            self.height() / 2,
            self.height() / 2,
        )

        # Curseur
        margin = self.height() / 10

        d = self.height() - 2 * margin

        x = margin + (self.width() - d - 2 * margin) * self._anim_pos

        knob_rect = QRectF(x, margin, d, d)

        painter.setBrush(QColor(255, 255, 255) if self._checked else QColor(40, 40, 40))

        painter.drawEllipse(knob_rect)

        # Icône
        center = knob_rect.center()

        if self._checked:
            _dessiner_soleil(painter=painter, centre=center, taille=d)
        else:
            _dessiner_lune(
                painter=painter, centre=center, taille=d, phase=phase_lunaire()
            )
