################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_7                                #
# Onglet 4.7.6 – Barre de défilement : échelle de latitudes et curseur         #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPen, QPolygonF
from PyQt6.QtWidgets import QScrollBar, QStyle, QStyleOptionSlider

from _4_Interface._4_1_Onglets.onglet_4.onglet_4_4.onglet_4_4_10_outils import (
    degrade_horizontal,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_7.onglet_4_7_1_style_parchemin import (
    LAITON,
    LAITON_CLAIR,
    LAITON_SOMBRE,
    LISSAGE,
    PRUNE,
)


# 1 -- Barre de défilement -----------------------------------------------------


class BarreLatitudes(QScrollBar):
    """Échelle de latitudes des vieilles cartes, sur laquelle glisse un curseur.

    La longueur du curseur de laiton suit la partie visible du parchemin.
    """

    LARGEUR = 16
    PAS = 13.0

    def __init__(self, parent=None):
        super().__init__(Qt.Orientation.Vertical, parent)

        self.setSingleStep(31)
        self.setAttribute(Qt.WidgetAttribute.WA_Hover)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.opacite = 1.0

        # Le style ne sert qu'à la géométrie ; le dessin est fait ci-dessous.
        self.setStyleSheet(f"""
            QScrollBar:vertical {{
                background: transparent; border: none;
                width: {self.LARGEUR}px; margin: 3px 0px;
            }}
            QScrollBar::handle:vertical {{
                background: transparent; min-height: 40px; margin: 0px;
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0px;
            }}
        """)

    def set_opacite(self, opacite: float) -> None:
        """Fait apparaître ou disparaître la barre en fondu."""

        self.opacite = opacite
        self.setVisible(opacite > 0)
        self.update()

    def _rect_curseur(self) -> QRectF:
        """Zone occupée par le curseur selon le style Qt."""

        option = QStyleOptionSlider()
        self.initStyleOption(option)

        return QRectF(
            self.style().subControlRect(
                QStyle.ComplexControl.CC_ScrollBar,
                option,
                QStyle.SubControl.SC_ScrollBarSlider,
                self,
            )
        )

    def paintEvent(self, event):

        painter = QPainter(self)
        painter.setRenderHints(LISSAGE)
        painter.setOpacity(self.opacite)

        # Échelle : cases claires et foncées en alternance
        x = self.width() / 2
        rail = QRectF(x - 3.5, 3, 7, self.height() - 6)
        painter.fillRect(rail.translated(1.5, 1.5), QColor(18, 8, 18, 110))
        painter.fillRect(rail, QColor("#F0E2BF"))
        n_cases = max(2, round(rail.height() / self.PAS))
        pas = rail.height() / n_cases
        for i in range(0, n_cases, 2):
            painter.fillRect(
                QRectF(rail.left(), rail.top() + i * pas, rail.width(), pas),
                QColor("#4A3040"),
            )
        painter.setPen(QPen(QColor(LAITON), 1.0))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRect(rail.adjusted(-0.5, -0.5, 0.5, 0.5))

        # Curseur de laiton, orné d'un losange prune
        actif = self.isSliderDown() or self.underMouse()
        curseur = self._rect_curseur()
        curseur = QRectF(x - 6.5, curseur.top() + 1, 13, curseur.height() - 2)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(18, 8, 18, 95))
        painter.drawRoundedRect(curseur.translated(1.3, 2), 4, 4)
        painter.setPen(QPen(QColor("#4F3510"), 0.8))
        painter.setBrush(
            degrade_horizontal(
                curseur,
                (0.0, "#A87B32"),
                (0.3, "#FFF6D6" if actif else LAITON_CLAIR),
                (0.62, "#E3B95F" if actif else LAITON),
                (1.0, LAITON_SOMBRE),
            )
        )
        painter.drawRoundedRect(curseur, 4, 4)

        centre = curseur.center()
        painter.setPen(QPen(QColor(79, 53, 16, 170), 0.9))
        for ecart in (-13, -10, 10, 13):
            painter.drawLine(
                centre + QPointF(-3.5, ecart), centre + QPointF(3.5, ecart)
            )
        painter.setPen(QPen(QColor("#4F3510"), 0.6))
        painter.setBrush(QColor(PRUNE))
        painter.drawPolygon(
            QPolygonF(
                [
                    centre + QPointF(dx, dy)
                    for dx, dy in ((-3.4, 0), (0, -5.4), (3.4, 0), (0, 5.4))
                ]
            )
        )
