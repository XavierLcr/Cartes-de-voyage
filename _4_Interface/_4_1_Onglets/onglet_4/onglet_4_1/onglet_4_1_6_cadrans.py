################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_1                                #
# Onglet 4.1.6 – Pupitre : un cadran lumineux par continent                    #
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
    QConicalGradient,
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
    LISSAGE,
    LUMIERES,
    TEXTE,
    TEXTE_DISCRET,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_3.onglet_4_3_8_dessin import (
    police_technique,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_4.onglet_4_4_10_outils import (
    dessiner_tache,
    melanger,
)

N_SEGMENTS = 24


# 1 -- Boîtier d'un cadran -----------------------------------------------------


def police_nom(taille: int) -> QFont:
    """Police des noms de continents."""

    police = QFont(police_technique())
    police.setPixelSize(taille)
    police.setWeight(QFont.Weight.DemiBold)

    return police


@lru_cache(maxsize=8)
def _image_cadran(rayon: float, ratio: float) -> QPixmap:
    """Lunette de métal, fond sombre et segments éteints, communs aux cadrans."""

    cote = 2 * rayon + 8
    image = QPixmap(round(cote * ratio), round(cote * ratio))
    image.setDevicePixelRatio(ratio)
    image.fill(Qt.GlobalColor.transparent)
    centre = QPointF(cote / 2, cote / 2)

    painter = QPainter(image)
    painter.setRenderHints(LISSAGE)
    dessiner_tache(
        painter, centre + QPointF(0, 2), rayon + 3, rayon + 3, QColor(0, 0, 0, 170), 0.8
    )

    # Lunette tournée, aux reflets opposés
    metal = QConicalGradient(centre, 60)
    for position, couleur in (
        (0.0, "#C9D3E6"),
        (0.13, "#5F6B84"),
        (0.36, "#2F374A"),
        (0.5, "#8C98B2"),
        (0.64, "#2B3244"),
        (0.87, "#667391"),
        (1.0, "#C9D3E6"),
    ):
        metal.setColorAt(position, QColor(couleur))
    painter.setPen(QPen(QColor("#10131C"), 0.8))
    painter.setBrush(metal)
    painter.drawEllipse(centre, rayon, rayon)

    # Fond
    fond = QRadialGradient(centre - QPointF(0, rayon * 0.35), rayon * 1.3)
    fond.setColorAt(0.0, QColor("#1A2550"))
    fond.setColorAt(1.0, QColor("#060A1A"))
    painter.setBrush(fond)
    painter.setPen(QPen(QColor("#04060E"), 1.2))
    painter.drawEllipse(centre, rayon * 0.87, rayon * 0.87)

    painter.end()
    return image


# 2 -- Cadran ------------------------------------------------------------------


class Cadran(QAbstractButton):
    """Nombre de pays visités d'un continent, entouré de segments lumineux.

    Les segments allumés donnent la part des pays visités. Un clic emmène la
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
        """Fait monter le compteur pendant l'allumage de la carte."""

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

        couleur = QColor(LUMIERES[self.continent])
        eclat = max(self._survol, float(self.isChecked()), 0.7 * self.hasFocus())

        # Place du nom : une ligne, ou deux s'il est trop long
        hauteur_nom = 28.0
        rayon = min((self.height() - hauteur_nom) / 2 - 3, self.width() / 2 - 5, 40.0)
        rayon = math.floor(2 * max(8.0, rayon)) / 2
        bloc = 2 * rayon + 6 + hauteur_nom
        centre = QPointF(self.width() / 2, (self.height() - bloc) / 2 + rayon + 3)

        if eclat > 0:
            dessiner_tache(
                painter,
                centre,
                rayon * 1.45,
                rayon * 1.45,
                _QColor_avec_alpha(couleur, round(105 * eclat)),
                coeur=0.4,
            )

        boitier = _image_cadran(rayon, self.devicePixelRatioF())
        demi = boitier.deviceIndependentSize().width() / 2
        painter.drawPixmap(centre - QPointF(demi, demi), boitier)

        # Segments : au moins un dès le premier pays, tous seulement à la fin
        part = self._visites / self._total
        allumes = round(part * N_SEGMENTS)
        if self._visites:
            allumes = max(1, allumes)
        if self._visites < self._total:
            allumes = min(N_SEGMENTS - 1, allumes)
        allumes *= self._avancement

        anneau = rayon * 0.72
        cadre = QRectF(-anneau, -anneau, 2 * anneau, 2 * anneau).translated(centre)
        pas = 360 / N_SEGMENTS
        for etat in (False, True):
            epaisseur = rayon * 0.15
            traits = [QPen(QColor(120, 142, 205, 58), epaisseur)]
            if etat:
                traits = [
                    QPen(_QColor_avec_alpha(couleur, 70), epaisseur * 2.1),
                    QPen(melanger(couleur, "#FFFFFF", 0.12), epaisseur),
                ]
            for trait in traits:
                trait.setCapStyle(Qt.PenCapStyle.FlatCap)
                painter.setPen(trait)
                for i in range(N_SEGMENTS):
                    if (i < allumes) == etat:
                        painter.drawArc(
                            cadre,
                            round(16 * (90 - (i + 0.14) * pas)),
                            round(-16 * pas * 0.72),
                        )

        # Nombre de pays visités
        police = QFont(police_technique())
        police.setPixelSize(max(9, round(rayon * 0.66)))
        police.setWeight(QFont.Weight.Bold)
        painter.setFont(police)
        painter.setPen(QColor(TEXTE if self._visites else TEXTE_DISCRET))
        painter.drawText(
            QRectF(centre.x() - rayon, centre.y() - rayon, 2 * rayon, 2 * rayon),
            Qt.AlignmentFlag.AlignCenter,
            str(round(self._visites * self._avancement)),
        )

        self._dessiner_nom(
            painter,
            QRectF(1, centre.y() + rayon + 3, self.width() - 2, hauteur_nom + 2),
            melanger(TEXTE_DISCRET, melanger(couleur, "#FFFFFF", 0.45), eclat),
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

        self.cadrans = {continent: Cadran(continent) for continent in LUMIERES}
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
        """N'allume que le cadran du continent donné."""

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

        for taille in (12, 11, 10, 9, 8):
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
        """Suit l'allumage de la carte."""

        for cadran in self.cadrans.values():
            cadran.set_avancement(avancement)
