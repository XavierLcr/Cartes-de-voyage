################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_7                                #
# Onglet 4.7.9 – Choix du modèle : porte-étiquette de tiroir                   #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QPointF, QRectF, QSize, Qt
from PyQt6.QtGui import QColor, QFontMetricsF, QPainter, QPen, QPolygonF
from PyQt6.QtWidgets import QComboBox, QSizePolicy

from _4_Interface._4_1_Onglets.onglet_4.onglet_4_3.onglet_4_3_8_dessin import (
    RIVET_LAITON,
    dessiner_ombre,
    dessiner_rivet,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_4.onglet_4_4_10_outils import (
    degrade_vertical,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_7.onglet_4_7_1_style_parchemin import (
    ENCRE,
    ENCRE_PRUNE,
    LISSAGE,
    laiton,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_7.onglet_4_7_5_pages import (
    creer_police,
    police_livre,
)


# 1 -- Choix du modèle ---------------------------------------------------------


class ChoixModele(QComboBox):
    """Étiquette de papier glissée dans un porte-étiquette de laiton."""

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setFixedHeight(50)
        self.setMaximumWidth(190)
        self.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMaxVisibleItems(12)
        self.setAttribute(Qt.WidgetAttribute.WA_Hover)

        # L'étiquette est dessinée ci-dessous ; le style habille la liste.
        self.setStyleSheet(f"""
            QComboBox, QComboBox:hover, QComboBox:focus, QComboBox:disabled {{
                background: transparent;
                border: none;
                padding: 0px;
            }}
            QComboBox::drop-down {{ border: none; width: 0px; }}
            QComboBox QAbstractItemView {{
                background-color: #3B2145;
                color: #F6ECD6;
                border: 2px solid #CFA24C;
                border-radius: 0px;
                outline: none;
                padding: 4px;
                font-family: "{police_livre()}";
                font-size: 14px;
            }}
            QComboBox QAbstractItemView::item {{
                min-height: 24px;
                padding: 0px 10px;
                border-radius: 4px;
                color: #F6ECD6;
            }}
            QComboBox QAbstractItemView::item:hover,
            QComboBox QAbstractItemView::item:selected {{
                background-color: #7A4F8C;
                color: #FFF6DE;
            }}
        """)

    # 1.1 -- Dimensions --------------------------------------------------------

    def sizeHint(self) -> QSize:
        return QSize(190, 50)

    def minimumSizeHint(self) -> QSize:
        return QSize(130, 50)

    def showPopup(self):
        """Élargit la liste pour montrer les noms en entier."""

        contenu = self.view().sizeHintForColumn(0) + 16
        self.view().setMinimumWidth(max(self.width(), contenu))
        super().showPopup()

    # 1.2 -- Molette -----------------------------------------------------------

    def wheelEvent(self, event):
        """La molette ne doit pas changer de modèle par inadvertance."""

        if self.hasFocus():
            super().wheelEvent(event)
        else:
            event.ignore()

    # 1.3 -- Dessin ------------------------------------------------------------

    def paintEvent(self, event):
        """Dessine le cadre de laiton, l'étiquette et le nom du modèle."""

        painter = QPainter(self)
        painter.setRenderHints(LISSAGE)

        actif = self.isEnabled()
        eclat = actif and (self.underMouse() or self.hasFocus())

        # Plaque de laiton et ses deux vis
        cadre = QRectF(3, 2, self.width() - 6, self.height() - 7)
        dessiner_ombre(painter, cadre, rayon=7, diffusion=4, decalage=2.5, alpha=120)
        painter.setPen(QPen(QColor("#4F3510"), 0.9))
        painter.setBrush(laiton(cadre, clarte=108 if eclat else 100))
        painter.drawRoundedRect(cadre, 7, 7)
        for x in (cadre.left() + 8.5, cadre.right() - 8.5):
            dessiner_rivet(
                painter, QPointF(x, cadre.center().y()), 3.4, RIVET_LAITON, fente=True
            )

        # Étiquette en creux : ombre en haut, reflet en bas
        carte = cadre.adjusted(17, 6, -17, -6)
        painter.setPen(QPen(QColor("#6B4A1C"), 1.0))
        painter.setBrush(
            degrade_vertical(
                carte,
                (0.0, "#CDBB92"),
                (0.18, "#F6ECD2" if actif else "#DCCFB0"),
                (1.0, "#EADBB6" if actif else "#CFC09C"),
            )
        )
        painter.drawRoundedRect(carte, 2.5, 2.5)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor(94, 45, 99, 110 if actif else 60), 0.8))
        painter.drawRoundedRect(carte.adjusted(3, 3, -3, -3), 1.5, 1.5)

        # Flèche
        droite = QPointF(carte.right() - 15, carte.center().y() + 0.5)
        painter.setPen(Qt.PenStyle.NoPen)
        teinte = QColor(ENCRE_PRUNE)
        teinte.setAlpha(255 if actif else 90)
        painter.setBrush(teinte)
        painter.drawPolygon(
            QPolygonF(
                [
                    droite + QPointF(-4.5, -2.4),
                    droite + QPointF(4.5, -2.4),
                    droite + QPointF(0, 3.2),
                ]
            )
        )

        # Nom du modèle, réduit puis abrégé s'il est trop long
        zone = carte.adjusted(10, 0, -25, 0)
        for pixels in (15, 14, 13, 12):
            police = creer_police(police_livre(), pixels, gras=True)
            mesures = QFontMetricsF(police)
            if mesures.horizontalAdvance(self.currentText()) <= zone.width():
                break
        encre = QColor(ENCRE)
        encre.setAlpha(255 if actif else 130)
        painter.setFont(police)
        painter.setPen(encre)
        painter.drawText(
            zone,
            int(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft),
            mesures.elidedText(
                self.currentText(), Qt.TextElideMode.ElideMiddle, zone.width()
            ),
        )
