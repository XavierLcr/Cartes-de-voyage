################################################################################
# Projet de cartes de voyage                                                   #
# _0_Utilitaires                                                               #
# 0.25 – Barre de défilement à dessiner soi-même                               #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QRectF, Qt
from PyQt6.QtWidgets import QScrollBar, QStyle, QStyleOptionSlider


# 1 -- Barre de défilement -----------------------------------------------------


class BarreDessinee(QScrollBar):
    """
    Barre verticale dont Qt gère la géométrie et la souris, mais pas le dessin.

    Chaque barre définit ``paintEvent``, à l'aide de ``rect_curseur`` et ``actif``.
    """

    LARGEUR = 18
    MARGE = 0  # place laissée au-dessus et en dessous du curseur
    CURSEUR_MIN = 44  # plus petite longueur du curseur
    PAS_MOLETTE = 24

    def __init__(self, parent=None):

        super().__init__(Qt.Orientation.Vertical, parent)
        self.setSingleStep(self.PAS_MOLETTE)
        self.setAttribute(Qt.WidgetAttribute.WA_Hover)

        # Le style ne sert qu'à la géométrie.
        self.setStyleSheet(f"""
            QScrollBar:vertical {{
                background: transparent; border: none;
                width: {self.LARGEUR}px; margin: {self.MARGE}px 0px;
            }}
            QScrollBar::handle:vertical {{
                background: transparent; margin: 0px;
                min-height: {self.CURSEUR_MIN}px;
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0px;
            }}
        """)

    def rect_curseur(self) -> QRectF:
        """Zone occupée par le curseur."""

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

    def actif(self) -> bool:
        """Dit si la souris est sur la barre, ou tient le curseur."""

        return self.isSliderDown() or self.underMouse()
