################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_3                                #
# Onglet 4.3.6 – SpinBox des recommandations                                   #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPolygonF
from PyQt6.QtWidgets import QSpinBox, QStyle, QStyleOptionSpinBox


# 1 -- Classe du sélecteur -----------------------------------------------------


class SpinBoxGare(QSpinBox):
    """
    SpinBox compact inspiré d'un petit compteur de pupitre ferroviaire.

    Il reprend les matières du bouton principal : plaque émaillée sombre, cadre
    en laiton et chiffres crème, avec les commandes intégrées à droite.
    """

    LARGEUR_BOUTONS = 20

    def __init__(
        self,
        minimum: int = 5,
        maximum: int = 100,
        valeur: int = 20,
        pas: int = 1,
        parent=None,
    ):
        """Configure la plage, la valeur et l'apparence du compteur."""
        super().__init__(parent)

        self.setRange(minimum, maximum)
        self.setSingleStep(pas)
        self.setValue(valeur)

        # Widget volontairement compact, avec une largeur laissée libre.
        self.setFixedHeight(32)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setAccelerated(True)

        self.setStyleSheet(f"""
            QSpinBox {{
                background-color: qlineargradient(
                    x1: 0, y1: 0, x2: 0, y2: 1,
                    stop: 0 #2C5047, stop: 0.45 #1F3F39, stop: 1 #122A27
                );
                color: #F3E9CD;

                border: 2px solid #A47D3B;
                border-radius: 6px;

                padding-left: 10px;
                padding-right: {self.LARGEUR_BOUTONS}px;

                font-size: 12px;
                font-weight: 600;

                selection-background-color: #A47D3B;
                selection-color: #FFFFFF;
            }}

            QSpinBox:hover, QSpinBox:focus {{
                border-color: #D0A450;
            }}

            QSpinBox::up-button, QSpinBox::down-button {{
                subcontrol-origin: padding;
                width: {self.LARGEUR_BOUTONS}px;
                background-color: rgba(255, 255, 255, 14);
                border-left: 1px solid rgba(208, 164, 80, 120);
            }}

            QSpinBox::up-button {{
                subcontrol-position: top right;
                border-top-right-radius: 4px;
                border-bottom: 1px solid rgba(208, 164, 80, 80);
            }}

            QSpinBox::down-button {{
                subcontrol-position: bottom right;
                border-bottom-right-radius: 4px;
            }}

            QSpinBox::up-button:hover, QSpinBox::down-button:hover {{
                background-color: rgba(208, 164, 80, 90);
            }}

            QSpinBox::up-button:pressed, QSpinBox::down-button:pressed {{
                background-color: rgba(208, 164, 80, 150);
            }}

            /* Les flèches sont tracées dans paintEvent. */
            QSpinBox::up-arrow, QSpinBox::down-arrow {{
                width: 0px;
                height: 0px;
            }}

            QSpinBox:disabled {{
                color: rgba(243, 233, 205, 120);
                border-color: #6B5630;
            }}
        """)

    # --------------------------------------------------------------------------
    # Flèches
    # --------------------------------------------------------------------------

    def paintEvent(self, event):
        """Ajoute les flèches, que Qt ne dessine plus sur un bouton stylisé."""

        super().paintEvent(event)

        option = QStyleOptionSpinBox()
        self.initStyleOption(option)

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(Qt.PenStyle.NoPen)

        etapes = QSpinBox.StepEnabledFlag
        for zone, sens, etape in (
            (QStyle.SubControl.SC_SpinBoxUp, -1, etapes.StepUpEnabled),
            (QStyle.SubControl.SC_SpinBoxDown, 1, etapes.StepDownEnabled),
        ):
            centre = QRectF(
                self.style().subControlRect(
                    QStyle.ComplexControl.CC_SpinBox, option, zone, self
                )
            ).center()

            # Flèche estompée lorsque la valeur limite est atteinte
            possible = self.isEnabled() and etape in self.stepEnabled()
            painter.setBrush(QColor(243, 233, 205, 235 if possible else 80))
            painter.drawPolygon(
                QPolygonF(
                    [
                        centre + QPointF(-4, -2 * sens),
                        centre + QPointF(4, -2 * sens),
                        centre + QPointF(0, 2.6 * sens),
                    ]
                )
            )

    # --------------------------------------------------------------------------
    # Molette
    # --------------------------------------------------------------------------

    def wheelEvent(self, event):
        """
        Évite de modifier accidentellement la valeur pendant le défilement
        général de l'onglet : la molette agit uniquement si le widget a
        explicitement le focus.
        """

        if self.hasFocus():
            super().wheelEvent(event)
        else:
            event.ignore()
