################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_2                                           #
# Onglet 2.7 – Note et commentaire d'un voyage                                 #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from functools import lru_cache
from math import cos, pi, sin

from PyQt6.QtCore import QPointF, QRectF, Qt, pyqtSignal
from PyQt6.QtGui import QColor, QPainter, QPainterPath, QPen, QPolygonF
from PyQt6.QtWidgets import QPlainTextEdit, QSizePolicy, QWidget

from _0_Utilitaires._0_02_couleurs import melanger
from _0_Utilitaires._0_07_voyages import NOTE_MAX
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_01_dessin import (
    LAITON,
    couleur_element,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_15_parchemin import (
    _dessiner_icone_parchemin,
)


# 1 -- Dessin des étoiles et du parchemin --------------------------------------


@lru_cache(maxsize=16)
def silhouette_etoile(rayon: float) -> QPainterPath:
    """Donne le contour d'une étoile à cinq branches, centrée sur l'origine."""

    etoile = QPainterPath()
    etoile.addPolygon(
        QPolygonF(
            [
                QPointF(
                    sin(i * pi / 5) * rayon * (1 if i % 2 == 0 else 0.48),
                    -cos(i * pi / 5) * rayon * (1 if i % 2 == 0 else 0.48),
                )
                for i in range(10)
            ]
        )
    )
    etoile.closeSubpath()
    return etoile


def largeur_etoiles(taille: float) -> float:
    """Donne la largeur occupée par les cinq étoiles."""

    return taille * (1 + 1.18 * (NOTE_MAX - 1))


def dessiner_etoiles(
    painter: QPainter,
    gauche: QPointF,
    taille: float,
    note: int,
    couleur: QColor,
    vide: QColor,
):
    """
    Dessine une note : des étoiles pleines, puis les étoiles vides qui restent.

    gauche : milieu du bord gauche de la première étoile.
    vide : couleur des étoiles qui ne sont pas obtenues.
    """

    painter.save()
    for i in range(NOTE_MAX):
        teinte = couleur if i < note else vide
        # Le trait arrondit les pointes. L'étoile, plus haute que basse, descend
        # un peu pour paraître centrée.
        painter.setPen(
            QPen(
                teinte,
                taille * 0.12,
                Qt.PenStyle.SolidLine,
                Qt.PenCapStyle.RoundCap,
                Qt.PenJoinStyle.RoundJoin,
            )
        )
        painter.setBrush(teinte)
        painter.drawPath(
            silhouette_etoile(taille * 0.46).translated(
                gauche.x() + taille * (0.5 + 1.18 * i), gauche.y() + taille * 0.04
            )
        )
    painter.restore()


def dessiner_commentaire(painter: QPainter, centre: QPointF, taille: float):
    """Dessine un parchemin, agrandi car il est plus étroit que les autres icônes."""

    _dessiner_icone_parchemin(painter, centre, taille * 1.4)


# 2 -- Choix de la note --------------------------------------------------------


class NoteEtoiles(QWidget):
    """
    Cinq étoiles à cliquer. Un second clic sur la même étoile retire la note.

    Au clavier, les flèches et les chiffres de 0 à 5 changent aussi la note.
    """

    # Émis avec la nouvelle note, 0 s'il n'y en a plus
    note_changee = pyqtSignal(int)

    TAILLE = 21
    MARGE = 5

    def __init__(self, couleurs: dict, note: int = 0, parent=None):
        """couleurs : celles renvoyées par ``couleurs_onglet``."""

        super().__init__(parent)
        self.couleurs = couleurs
        self.note = note

        # Étoile sous la souris, 0 s'il n'y en a pas
        self.survol = 0

        self.setFixedSize(
            round(largeur_etoiles(self.TAILLE)) + 2 * self.MARGE, self.TAILLE + 11
        )
        self.setMouseTracking(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFocusPolicy(Qt.FocusPolicy.TabFocus)

    def definir_note(self, note: int):
        """Change la note, et le signale."""

        note = max(0, min(NOTE_MAX, note))
        if note != self.note:
            self.note = note
            self.note_changee.emit(note)
        self.update()

    def etoile_sous(self, x: float) -> int:
        """Donne le numéro de l'étoile placée à cette abscisse."""

        rang = (x - self.MARGE + self.TAILLE * 0.09) / (self.TAILLE * 1.18)
        return max(1, min(NOTE_MAX, int(rang) + 1))

    def paintEvent(self, event):
        """Dessine les étoiles, et un aperçu de la note sous la souris."""

        couleur = couleur_element(self.couleurs, "note", defaut=LAITON)
        fond = self.couleurs["fond"]
        if self.survol and self.survol != self.note:
            couleur = melanger(couleur, fond, 0.35)

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        if self.hasFocus():
            painter.setPen(QPen(self.couleurs["accent"], 1.2))
            painter.drawRoundedRect(QRectF(self.rect()).adjusted(1, 1, -1, -1), 8, 8)
        dessiner_etoiles(
            painter,
            QPointF(self.MARGE, self.height() / 2),
            self.TAILLE,
            self.survol or self.note,
            couleur,
            melanger(fond, self.couleurs["texte"], 0.15),
        )
        painter.end()

    def mouseMoveEvent(self, event):
        self.survol = self.etoile_sous(event.position().x())
        self.update()

    def leaveEvent(self, event):
        super().leaveEvent(event)
        self.survol = 0
        self.update()

    def mousePressEvent(self, event):
        """Choisit l'étoile cliquée, ou retire la note si c'était déjà elle."""

        if event.button() == Qt.MouseButton.LeftButton:
            etoile = self.etoile_sous(event.position().x())
            self.survol = 0
            self.definir_note(0 if etoile == self.note else etoile)

    def keyPressEvent(self, event):
        """Change la note avec les flèches, ou en tapant un chiffre."""

        touche = event.key()
        if touche in (Qt.Key.Key_Right, Qt.Key.Key_Up):
            self.definir_note(self.note + 1)
        elif touche in (Qt.Key.Key_Left, Qt.Key.Key_Down):
            self.definir_note(self.note - 1)
        elif Qt.Key.Key_0 <= touche <= Qt.Key.Key_0 + NOTE_MAX:
            self.definir_note(touche - Qt.Key.Key_0)
        else:
            super().keyPressEvent(event)


# 3 -- Commentaire -------------------------------------------------------------


class ChampCommentaire(QPlainTextEdit):
    """Champ de texte d'une ligne, qui s'agrandit quand le texte s'allonge."""

    LIGNES_MAX = 3

    # Bord et marge du style principal, au-dessus et en dessous du texte
    MARGES = 18

    def __init__(self, texte: str = "", parent=None):
        super().__init__(parent)

        # La touche de tabulation passe au réglage suivant, comme ailleurs.
        self.setTabChangesFocus(True)
        self.document().setDocumentMargin(0)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.textChanged.connect(self._ajuster_hauteur)
        self.setPlainText(texte)
        self._ajuster_hauteur()

    def obtenir_texte(self) -> str:
        """Renvoie le commentaire, sans les espaces et les lignes vides du bord."""

        return self.toPlainText().strip()

    def _ajuster_hauteur(self):
        """Donne au champ la hauteur de son texte, jusqu'à trois lignes."""

        # La hauteur d'un texte simple est comptée en lignes affichées.
        lignes = round(self.document().documentLayout().documentSize().height())
        visibles = max(1, min(self.LIGNES_MAX, lignes))
        self.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
            if lignes > self.LIGNES_MAX
            else Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        self.setFixedHeight(
            visibles * self.fontMetrics().lineSpacing() + self.MARGES + 1
        )

    def resizeEvent(self, event):
        """Compte à nouveau les lignes, qui dépendent de la largeur."""

        super().resizeEvent(event)
        if event.size().width() != event.oldSize().width():
            self._ajuster_hauteur()

    def changeEvent(self, event):
        """Suit la taille de la police, donnée par le style à l'affichage."""

        super().changeEvent(event)
        if event.type() == event.Type.FontChange:
            self._ajuster_hauteur()
