################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_1/                                          #
# Onglet 1.01 – Godets de peinture, pour la couleur de l'arrière-plan          #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QPointF, QRectF, QSize, Qt, pyqtSignal
from PyQt6.QtGui import QColor, QPainter, QPainterPath, QPen
from PyQt6.QtWidgets import QAbstractButton, QButtonGroup, QHBoxLayout, QWidget

from _0_Utilitaires._0_21_mouvement import Mouvement
from _4_Interface._4_1_Onglets.onglet_1.onglet_1_02_vignettes import remplir_mer
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_dessin import (
    couleur_lisible,
    couleurs_pastille,
    dessiner_coche,
    melanger,
)

# 1 -- Godet -------------------------------------------------------------------


class Godet(QAbstractButton):
    """Petit godet d'aquarelle : une couleur au creux d'un bord de porcelaine."""

    TAILLE = 23

    def __init__(self, clef: str, couleur: QColor | None, couleurs: dict, parent=None):
        """couleur : None pour un fond transparent, montré par un damier."""

        super().__init__(parent)
        self.clef = clef
        self.couleur = couleur
        self.couleurs = couleurs
        self._au_clavier = False

        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedSize(self.sizeHint())

        self._relief = Mouvement(self, duree=150)
        self.toggled.connect(lambda _: self._relever())

    def sizeHint(self) -> QSize:

        return QSize(self.TAILLE, self.TAILLE)

    def _relever(self):
        """Le godet choisi, ou sous la souris, est un peu plus grand."""

        self._relief.aller(1.0 if self.isChecked() or self.underMouse() else 0.0)

    def enterEvent(self, event):

        super().enterEvent(event)
        self._relief.aller(1.0)

    def leaveEvent(self, event):

        super().leaveEvent(event)
        self._relief.aller(1.0 if self.isChecked() else 0.0)

    def focusInEvent(self, event):
        """Le repère du clavier ne s'affiche pas après un simple clic."""

        self._au_clavier = event.reason() in (
            Qt.FocusReason.TabFocusReason,
            Qt.FocusReason.BacktabFocusReason,
        )
        super().focusInEvent(event)

    def keyPressEvent(self, event):
        """Les flèches passent d'un godet à l'autre."""

        self._au_clavier = True
        super().keyPressEvent(event)

    def paintEvent(self, event):

        contour = couleurs_pastille(self.couleurs, "fond_de_carte")[0]
        centre = QPointF(self.width() / 2, self.height() / 2)
        rayon = 8.6 + 1.5 * self._relief.valeur

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # -- Porcelaine ----------------------------------------------------------
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(30, 40, 80, 38))
        painter.drawEllipse(centre + QPointF(0, 1.2), rayon + 0.4, rayon + 0.4)
        painter.setBrush(QColor("#FBFCFF"))
        if self.isChecked():
            painter.setPen(QPen(contour, 1.8))
        else:
            painter.setPen(QPen(melanger("#FFFFFF", "#7683A8", 0.55), 0.9))
        painter.drawEllipse(centre, rayon, rayon)

        # -- Couleur -------------------------------------------------------------
        r = rayon - 2.8
        creux = QPainterPath()
        creux.addEllipse(centre, r, r)
        zone = QRectF(centre.x() - r, centre.y() - r, 2 * r, 2 * r)
        painter.save()
        painter.setClipPath(creux)
        remplir_mer(painter, zone, self.couleur, carreau=3.6)
        painter.restore()
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor(40, 55, 100, 60), 0.8))
        painter.drawPath(creux)

        # -- Choix ---------------------------------------------------------------
        if self.isChecked():
            encre = couleur_lisible(self.couleur or QColor("#FFFFFF"))
            cote = 1.5 * r
            coche = QRectF(centre.x() - cote / 2, centre.y() - cote / 2, cote, cote)
            dessiner_coche(painter, coche, encre)
        if self.hasFocus() and self._au_clavier:
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(QPen(self.couleurs["texte"], 1.0, Qt.PenStyle.DotLine))
            painter.drawEllipse(centre, 11.0, 11.0)
        painter.end()


# 2 -- Rangée de godets --------------------------------------------------------


class ChoixFond(QWidget):
    """Choix de la couleur de l'arrière-plan des cartes, un godet par couleur."""

    couleur_changee = pyqtSignal()

    def __init__(self, arriere_plans: dict, couleurs: dict, parent=None):
        """arriere_plans : couleur de chaque fond, « none » s'il est transparent."""

        super().__init__(parent)
        ligne = QHBoxLayout(self)
        ligne.setContentsMargins(0, 0, 0, 0)
        ligne.setSpacing(0)

        self.groupe = QButtonGroup(self)
        self.godets = {}
        for clef, couleur in arriere_plans.items():
            godet = Godet(
                clef, None if couleur == "none" else QColor(couleur), couleurs, self
            )
            self.godets[clef] = godet
            self.groupe.addButton(godet)
            ligne.addWidget(godet)

        self.choisir(None)
        self.groupe.buttonToggled.connect(
            lambda _, choisi: self.couleur_changee.emit() if choisi else None
        )

    def set_langue(self, noms: dict):
        """Donne aux godets le nom de leur couleur, visible au survol."""

        for clef, godet in self.godets.items():
            nom = noms.get(clef, clef)
            godet.setToolTip(nom)
            godet.setAccessibleName(nom)

    def set_couleurs(self, couleurs: dict):
        """Applique les couleurs renvoyées par ``couleurs_onglet``."""

        for godet in self.godets.values():
            godet.couleurs = couleurs
            godet.update()

    def choisir(self, clef: str | None):
        """Choisit un fond par sa clef, ou le premier si elle est inconnue."""

        self.godets.get(clef, next(iter(self.godets.values()))).setChecked(True)

    def clef(self) -> str:
        """Renvoie la clef du fond choisi."""

        return self.groupe.checkedButton().clef

    def couleur(self) -> QColor | None:
        """Renvoie la couleur choisie, ou None pour un fond transparent."""

        return self.groupe.checkedButton().couleur
