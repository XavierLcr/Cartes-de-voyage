################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_1                                #
# Onglet 4.1.6 – Pupitre : un cadran de laiton par continent                   #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math
from functools import lru_cache

from PyQt6.QtCore import (
    QEasingCurve,
    QPointF,
    QRectF,
    Qt,
    QVariantAnimation,
    pyqtSignal,
)
from PyQt6.QtGui import (
    QColor,
    QFont,
    QFontMetricsF,
    QPainter,
    QPen,
    QPixmap,
    QRadialGradient,
)
from PyQt6.QtWidgets import QAbstractButton, QHBoxLayout, QSizePolicy, QWidget

from _0_Utilitaires._0_3_fonctions_utiles_pyqt6 import _QColor_avec_alpha
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_1.onglet_4_1_1_theme import (
    CONTOUR_LAITON,
    COULEURS,
    ENCRE,
    ENCRE_DISCRETE,
    IVOIRE,
    IVOIRE_DISCRET,
    LAITON_CLAIR,
    LISSAGE,
    PORCELAINE,
    PORCELAINE_OMBRE,
    laiton_tourne,
    police_marine,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_4.onglet_4_4_10_outils import (
    dessiner_tache,
    melanger,
)

N_SEGMENTS = 24


# 1 -- Boîtier d'un cadran -----------------------------------------------------


def police_nom(taille: int) -> QFont:
    """Police des noms de continents."""

    police = QFont(police_marine())
    police.setPixelSize(taille)
    police.setWeight(QFont.Weight.DemiBold)

    return police


@lru_cache(maxsize=8)
def _image_cadran(rayon: float, ratio: float) -> QPixmap:
    """Lunette de laiton et fond de porcelaine, communs aux cadrans."""

    cote = 2 * rayon + 8
    image = QPixmap(round(cote * ratio), round(cote * ratio))
    image.setDevicePixelRatio(ratio)
    image.fill(Qt.GlobalColor.transparent)
    centre = QPointF(cote / 2, cote / 2)

    painter = QPainter(image)
    painter.setRenderHints(LISSAGE)
    dessiner_tache(
        painter,
        centre + QPointF(0, 2),
        rayon + 3,
        rayon + 3,
        QColor(4, 20, 28, 150),
        0.8,
    )

    # Lunette tournée, aux reflets opposés
    painter.setPen(QPen(QColor(CONTOUR_LAITON), 0.8))
    painter.setBrush(laiton_tourne(centre))
    painter.drawEllipse(centre, rayon, rayon)

    # Fond, à l'ombre de la lunette sur son bord
    fond = QRadialGradient(centre + QPointF(0, rayon * 0.1), rayon * 0.98)
    fond.setColorAt(0.0, QColor(PORCELAINE))
    fond.setColorAt(0.78, QColor(PORCELAINE))
    fond.setColorAt(1.0, QColor(PORCELAINE_OMBRE))
    painter.setBrush(fond)
    painter.setPen(QPen(QColor(CONTOUR_LAITON), 0.9))
    painter.drawEllipse(centre, rayon * 0.87, rayon * 0.87)

    painter.end()
    return image


# 2 -- Cadran ------------------------------------------------------------------


class Cadran(QAbstractButton):
    """Nombre de pays visités d'un continent, entouré de segments émaillés.

    Les segments colorés donnent la part des pays visités. Un clic emmène la
    carte vers le continent, un second la ramène au monde entier.
    """

    survole = pyqtSignal(str)

    def __init__(self, continent: str, parent=None):
        super().__init__(parent)

        self.continent = continent
        self._visites, self._total = 0, 1
        self._avancement = 1.0
        self.taille_nom = 12

        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        # Animation du survol, entre 0 et 1
        self._survol = 0.0
        self._animation = QVariantAnimation(self)
        self._animation.setDuration(180)
        self._animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._animation.valueChanged.connect(self._mettre_a_jour_survol)

    # 2.1 -- État --------------------------------------------------------------

    def set_valeurs(self, visites: int, total: int) -> None:
        """Change le nombre de pays visités et le nombre de pays."""

        self._visites, self._total = visites, max(1, total)
        self.update()

    def set_avancement(self, avancement: float) -> None:
        """Fait monter le compteur pendant la pose des épingles."""

        self._avancement = avancement
        self.update()

    def _mettre_a_jour_survol(self, valeur) -> None:
        self._survol = float(valeur)
        self.update()

    def _animer_survol(self, destination: float) -> None:
        self._animation.stop()
        self._animation.setStartValue(self._survol)
        self._animation.setEndValue(destination)
        self._animation.start()

    def enterEvent(self, event):
        self._animer_survol(1.0)
        self.survole.emit(self.continent)
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._animer_survol(0.0)
        self.survole.emit("")
        super().leaveEvent(event)

    # 2.2 -- Dessin ------------------------------------------------------------

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHints(LISSAGE)

        couleur = QColor(COULEURS[self.continent])
        eclat = max(self._survol, float(self.isChecked()), 0.7 * self.hasFocus())

        # Place du nom : une ligne, ou deux s'il est trop long
        hauteur_nom = 28.0
        rayon = min((self.height() - hauteur_nom) / 2 - 3, self.width() / 2 - 5, 40.0)
        rayon = math.floor(2 * max(8.0, rayon)) / 2
        bloc = 2 * rayon + 6 + hauteur_nom
        centre = QPointF(self.width() / 2, (self.height() - bloc) / 2 + rayon + 3)

        boitier = _image_cadran(rayon, self.devicePixelRatioF())
        demi = boitier.deviceIndependentSize().width() / 2
        painter.drawPixmap(centre - QPointF(demi, demi), boitier)

        # Anneau poli autour du cadran survolé ou choisi
        if eclat > 0:
            anneau_clair = _QColor_avec_alpha(QColor(LAITON_CLAIR), round(255 * eclat))
            painter.setPen(QPen(anneau_clair, 2.2))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawEllipse(centre, rayon + 1.2, rayon + 1.2)

        # Segments : au moins un dès le premier pays, tous seulement à la fin
        part = self._visites / self._total
        remplis = round(part * N_SEGMENTS)
        if self._visites:
            remplis = max(1, remplis)
        if self._visites < self._total:
            remplis = min(N_SEGMENTS - 1, remplis)
        remplis *= self._avancement

        anneau = rayon * 0.72
        cadre = QRectF(-anneau, -anneau, 2 * anneau, 2 * anneau).translated(centre)
        pas = 360 / N_SEGMENTS
        for i in range(N_SEGMENTS):
            teinte = couleur if i < remplis else _QColor_avec_alpha(QColor(ENCRE), 30)
            trait = QPen(teinte, rayon * 0.17)
            trait.setCapStyle(Qt.PenCapStyle.FlatCap)
            painter.setPen(trait)
            painter.drawArc(
                cadre,
                round(16 * (90 - (i + 0.14) * pas)),
                round(-16 * pas * 0.72),
            )

        # Nombre de pays visités
        police = QFont(police_marine())
        police.setPixelSize(max(9, round(rayon * 0.72)))
        police.setWeight(QFont.Weight.Bold)
        painter.setFont(police)
        painter.setPen(QColor(ENCRE if self._visites else ENCRE_DISCRETE))
        painter.drawText(
            QRectF(centre.x() - rayon, centre.y() - rayon, 2 * rayon, 2 * rayon),
            Qt.AlignmentFlag.AlignCenter,
            str(round(self._visites * self._avancement)),
        )

        self._dessiner_nom(
            painter,
            QRectF(1, centre.y() + rayon + 3, self.width() - 2, hauteur_nom + 2),
            melanger(IVOIRE_DISCRET, IVOIRE, eclat),
        )

    def _dessiner_nom(self, painter: QPainter, zone: QRectF, couleur: QColor) -> None:
        """Écrit le nom du continent, sur deux lignes s'il est long."""

        painter.setFont(police_nom(self.taille_nom))
        painter.setPen(couleur)
        painter.drawText(
            zone,
            Qt.AlignmentFlag.AlignHCenter
            | Qt.AlignmentFlag.AlignTop
            | Qt.TextFlag.TextWordWrap,
            self.text(),
        )


# 3 -- Pupitre -----------------------------------------------------------------


class PupitreContinents(QWidget):
    """Rangée de cadrans, dans l'ordre des continents sur la carte."""

    # Continent à viser, vide pour le monde entier
    continent_choisi = pyqtSignal(str)
    continent_survole = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)

        rangee = QHBoxLayout(self)
        rangee.setContentsMargins(0, 0, 0, 0)
        rangee.setSpacing(2)

        self.cadrans = {continent: Cadran(continent) for continent in COULEURS}
        for cadran in self.cadrans.values():
            rangee.addWidget(cadran, stretch=1)
            cadran.clicked.connect(
                lambda coche, c=cadran.continent: self._choisir(c if coche else "")
            )
            cadran.survole.connect(self.continent_survole)

    def _choisir(self, continent: str) -> None:
        self.selectionner(continent)
        self.continent_choisi.emit(continent)

    def selectionner(self, continent: str) -> None:
        """Ne met en valeur que le cadran du continent donné."""

        for nom, cadran in self.cadrans.items():
            cadran.setChecked(nom == continent)

    def set_noms(self, noms: dict) -> None:
        """Change les noms, écrits à la plus grande taille qui leur convient à tous."""

        for continent, cadran in self.cadrans.items():
            cadran.setText(noms[continent])
        self._ajuster_noms()

    def _ajuster_noms(self) -> None:
        noms = [cadran.text() for cadran in self.cadrans.values()]
        largeur = self.width() / len(noms) - 6

        for taille in (14, 13, 12, 11, 10, 9, 8):
            metrics = QFontMetricsF(police_nom(taille), self)
            # Un nom composé peut passer sur deux lignes, de petite taille
            morceaux = noms if taille > 10 else " ".join(noms).split()
            if all(metrics.horizontalAdvance(m) <= largeur for m in morceaux):
                break

        for cadran in self.cadrans.values():
            cadran.taille_nom = taille
            cadran.update()

    def resizeEvent(self, event):
        self._ajuster_noms()
        super().resizeEvent(event)

    def set_avancement(self, avancement: float) -> None:
        """Suit la pose des épingles sur la carte."""

        for cadran in self.cadrans.values():
            cadran.set_avancement(avancement)
