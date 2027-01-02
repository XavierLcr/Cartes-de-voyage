################################################################################
# Projet de cartes de voyage                                                   #
# _0_Utilitaires                                                               #
# 0.18 – Liste déroulante avec une flèche                                      #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QPointF, QRect, Qt
from PyQt6.QtGui import QColor, QPainter, QPalette, QPen, QPolygonF
from PyQt6.QtWidgets import QComboBox, QStyledItemDelegate, QStyleOptionViewItem


# Donnée d'une ligne : précision écrite après son texte, dans la liste ouverte seulement
ROLE_MENTION = Qt.ItemDataRole.UserRole + 1


# 1 -- Lignes de la liste ------------------------------------------------------


class LigneDeListe(QStyledItemDelegate):
    """Lignes d'une liste déroulante, et trait qui sépare deux groupes de choix.

    Windows donne aux lignes une hauteur minimale, quel que soit leur texte : la
    hauteur est donc fixée ici.
    """

    # Espace au-dessus et au-dessous d'un texte, et hauteur d'une séparation
    MARGE = 4
    HAUTEUR_SEPARATION = 9

    @staticmethod
    def est_separation(ligne) -> bool:
        """Reconnaît une ligne ajoutée par `insertSeparator`."""

        return ligne.data(Qt.ItemDataRole.AccessibleDescriptionRole) == "separator"

    def initStyleOption(self, option, index):
        """Ajoute au texte d'une ligne sa mention, s'il y en a une."""

        super().initStyleOption(option, index)
        if mention := index.data(ROLE_MENTION):
            option.text = f"{option.text} – {mention}"

    def sizeHint(self, option, index):
        """Donne la taille d'une ligne, qui s'adapte au texte et à l'icône."""

        taille = super().sizeHint(option, index)
        if self.est_separation(index):
            taille.setHeight(self.HAUTEUR_SEPARATION)
            return taille

        ligne = QStyleOptionViewItem(option)
        self.initStyleOption(ligne, index)
        hauteur = ligne.fontMetrics.height()
        if ligne.features & QStyleOptionViewItem.ViewItemFeature.HasDecoration:
            hauteur = max(hauteur, ligne.decorationSize.height())
        taille.setHeight(hauteur + 2 * self.MARGE)
        return taille

    def paint(self, painter, option, index):
        """Dessine une ligne, ou le trait de séparation."""

        if not self.est_separation(index):
            super().paint(painter, option, index)
            return

        couleur = QColor(option.palette.color(QPalette.ColorRole.Text))
        couleur.setAlphaF(0.25)
        zone = option.rect
        painter.fillRect(
            QRect(zone.left() + 6, zone.center().y(), zone.width() - 12, 1), couleur
        )


# 2 -- Liste déroulante --------------------------------------------------------


class ListeDeroulante(QComboBox):
    """Liste déroulante dont la flèche suit la couleur du texte.

    Une feuille de style ne sait afficher une flèche qu'à partir d'une image, de
    couleur fixe. Elle est donc dessinée ici, pour convenir à tous les thèmes.
    """

    # Demi-largeur de la flèche et distance de son centre au bord droit
    DEMI_LARGEUR = 4.0
    DISTANCE_BORD = 14.0

    # Nombre de lignes visibles sans faire défiler la liste
    LIGNES_VISIBLES = 16

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setItemDelegate(LigneDeListe(self))
        self.setMaxVisibleItems(self.LIGNES_VISIBLES)

    def showPopup(self):
        """Ouvre la liste, assez large pour lire les choix en entier."""

        self.view().setMinimumWidth(
            max(self.width(), self.view().sizeHintForColumn(0) + 30)
        )
        super().showPopup()

    def paintEvent(self, event):
        """Dessine la liste, puis la flèche à droite."""

        super().paintEvent(event)
        self.dessiner_fleche(self.palette().color(QPalette.ColorRole.ButtonText))

    def dessiner_fleche(self, couleur: QColor):
        """Dessine la flèche, plus pâle quand la liste est bloquée."""

        couleur = QColor(couleur)
        couleur.setAlphaF(couleur.alphaF() * (0.75 if self.isEnabled() else 0.5))

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(
            QPen(
                couleur,
                1.6,
                Qt.PenStyle.SolidLine,
                Qt.PenCapStyle.RoundCap,
                Qt.PenJoinStyle.RoundJoin,
            )
        )

        x, y = self.width() - self.DISTANCE_BORD, self.height() / 2
        d = self.DEMI_LARGEUR
        painter.drawPolyline(
            QPolygonF(
                [
                    QPointF(x - d, y - d / 2),
                    QPointF(x, y + d / 2),
                    QPointF(x + d, y - d / 2),
                ]
            )
        )
        painter.end()
