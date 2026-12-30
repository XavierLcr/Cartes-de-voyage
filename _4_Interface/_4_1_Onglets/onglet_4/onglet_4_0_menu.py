################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/                                          #
# 4.0 – Menu de l'onglet de statistiques : un carnet de billets                #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from typing import Callable

from PyQt6.QtCore import QEasingCurve, QElapsedTimer, QRectF, QSize, Qt, QTimer
from PyQt6.QtGui import (
    QBrush,
    QColor,
    QFont,
    QFontMetricsF,
    QPainter,
    QPainterPath,
    QPen,
    QTextLayout,
    QTextOption,
    QTransform,
)
from PyQt6.QtWidgets import (
    QAbstractButton,
    QButtonGroup,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from _4_Interface._4_1_Onglets.onglet_2.onglet_2_dessin import (
    contour_billet,
    couleurs_onglet,
    couleurs_pastille,
    dessiner_billet,
    melanger,
    police,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_0_vignettes import creer_image

# Espace entre les billets et le bord du carnet, et longueur dont le billet choisi
# dépasse du carnet, vers sa page
MARGE = 9
DEPASSEMENT = 7


# 1 -- Texte -------------------------------------------------------------------


def couper_en_lignes(texte: str, fonte: QFont, largeur: float) -> list[str]:
    """Répartit un texte sur le moins de lignes possible, de longueurs proches."""

    def couper(place: float) -> list[str]:
        option = QTextOption()
        option.setWrapMode(QTextOption.WrapMode.WordWrap)
        mise_en_page = QTextLayout(texte, fonte)
        mise_en_page.setTextOption(option)
        mise_en_page.beginLayout()
        lignes = []
        while (ligne := mise_en_page.createLine()).isValid():
            ligne.setLineWidth(place)
            debut = ligne.textStart()
            lignes.append(texte[debut : debut + ligne.textLength()].strip())
        mise_en_page.endLayout()
        return lignes

    # Tant que le nombre de lignes ne change pas, un texte plus étroit est mieux
    # réparti. Aucun mot ne doit être coupé pour autant.
    lignes = couper(largeur)
    if len(lignes) > 1:
        mesure = QFontMetricsF(fonte)
        place = largeur - 3
        while place > 20:
            essai = couper(place)
            if len(essai) > len(lignes) or any(
                mesure.horizontalAdvance(ligne) > place for ligne in essai
            ):
                break
            lignes = essai
            place -= 3
    return lignes


# 2 -- Mouvement ---------------------------------------------------------------


class Mouvement(QTimer):
    """
    Valeur qui rejoint sa cible en douceur, pour un widget qui la dessine.

    Une page longue à s'ouvrir retarde les images : le mouvement reprend alors là
    où il en était, au lieu de sauter à la fin.
    """

    INTERVALLE = 15  # en millisecondes
    PAS_MAX = 34  # plus grande avancée entre deux images, en millisecondes

    def __init__(self, widget: QWidget, duree: int):

        super().__init__(widget)
        self.widget = widget
        self.duree = duree
        self.valeur = self.depart = self.cible = 0.0
        self.temps = 0

        self._chrono = QElapsedTimer()
        self._courbe = QEasingCurve(QEasingCurve.Type.OutCubic)
        self.setTimerType(Qt.TimerType.PreciseTimer)
        self.setInterval(self.INTERVALLE)
        self.timeout.connect(self._avancer)

    def aller(self, cible: float):
        """Part vers la cible, depuis la position du moment."""

        if cible == self.cible:
            return
        self.depart, self.cible, self.temps = self.valeur, float(cible), 0

        # Un widget caché se place tout de suite : il n'y a rien à montrer.
        if self.widget.isVisible():
            self._chrono.start()
            self.start()
        else:
            self.stop()
            self.valeur = self.cible

    def _avancer(self):

        self.temps += min(self._chrono.restart(), self.PAS_MAX)
        part = self._courbe.valueForProgress(min(1.0, self.temps / self.duree))
        self.valeur = self.depart + (self.cible - self.depart) * part
        if self.temps >= self.duree:
            self.valeur = self.cible
            self.stop()
        self.widget.update()


# 3 -- Billet ------------------------------------------------------------------


class BilletNav(QAbstractButton):
    """
    Billet qui ouvre une page : son décor sur le talon, son titre à droite.

    Le billet choisi glisse hors du carnet, vers sa page.
    """

    HAUTEURS = (46, 90)  # la plus petite, puis la plus grande
    PART_TALON_MAX = 0.34  # part de la largeur du billet
    PROPORTION_TALON = 1.16  # largeur du talon, pour une hauteur de 1
    TAILLES_POLICE = (14, 13, 12, 11, 10)
    INTERLIGNES_VIDES = 0.6  # place laissée libre au-dessus et en dessous du titre
    ZOOM_SURVOL = 0.07

    DUREE_GLISSE = 220  # en millisecondes
    DUREE_SURVOL = 160
    GLISSE_APPUI = 0.25  # part du chemin faite dès que la souris appuie

    def __init__(self, vignette: Callable, couleurs: dict, carnet: "CarnetNav"):
        """vignette : fonction qui dessine le décor de la page."""

        super().__init__(carnet)
        self.carnet = carnet
        self.vignette = vignette
        self.couleurs = couleurs

        self._image = None
        self._ratio = 1.0  # celui de l'écran où l'image a été dessinée
        self._lignes = []
        self._au_clavier = False

        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Expanding)
        self.setMinimumHeight(self.HAUTEURS[0])
        self.setMaximumHeight(self.HAUTEURS[1])

        self._glisse = Mouvement(self, duree=self.DUREE_GLISSE)
        self._survol = Mouvement(self, duree=self.DUREE_SURVOL)
        self.toggled.connect(self._glisse.aller)
        self.pressed.connect(self._commencer_a_sortir)
        self.released.connect(lambda: self._glisse.aller(self.isChecked()))

    def sizeHint(self) -> QSize:
        """Taille idéale, que le carnet adapte à la hauteur de la fenêtre."""

        return QSize(230, 62)

    # 3.1 -- Mouvements --------------------------------------------------------

    def _commencer_a_sortir(self):
        """Répond tout de suite à la souris, même si la page est longue à ouvrir."""

        if not self.isChecked():
            self._glisse.aller(self.GLISSE_APPUI)

    def enterEvent(self, event):
        """La vignette s'approche un peu quand la souris arrive."""

        self._survol.aller(1)
        super().enterEvent(event)

    def leaveEvent(self, event):
        """La vignette reprend sa place quand la souris repart."""

        self._survol.aller(0)
        super().leaveEvent(event)

    # 3.2 -- Clavier -----------------------------------------------------------

    def focusInEvent(self, event):
        """Le repère du clavier ne s'affiche pas après un simple clic."""

        self._au_clavier = event.reason() in (
            Qt.FocusReason.TabFocusReason,
            Qt.FocusReason.BacktabFocusReason,
        )
        super().focusInEvent(event)

    # 3.3 -- Contenu -----------------------------------------------------------

    def set_texte(self, texte: str):
        """Change le titre de la page."""

        self.setText(texte)
        self.carnet.desaccorder()

    def set_couleurs(self, couleurs: dict):
        """Applique les couleurs renvoyées par ``couleurs_onglet``."""

        self.couleurs = couleurs
        self.update()

    def resizeEvent(self, event):
        """La vignette et le titre dépendent de la taille du billet."""

        self.carnet.desaccorder()
        super().resizeEvent(event)

    def _zone_billet(self) -> QRectF:
        """
        Place du billet rangé dans le carnet.

        Elle commence sur un pixel entier de l'écran, même agrandi à 150 % : la
        vignette reste ainsi parfaitement nette.
        """

        return QRectF(
            MARGE + 1,
            2,
            self.width() - DEPASSEMENT - 2 * MARGE - 2,
            self.height() - 5,
        )

    def largeur_talon(self) -> float:
        """Largeur qui donne ses proportions à la vignette."""

        zone = self._zone_billet()
        return round(
            min(
                zone.height() * self.PROPORTION_TALON,
                zone.width() * self.PART_TALON_MAX,
            )
        )

    def _zone_titre(self, talon: float) -> QRectF:
        """Place du titre, à droite d'un talon de cette largeur."""

        return self._zone_billet().adjusted(talon + 11, 3, -10, -3)

    def _couper_titre(self, talon: float, taille: int) -> tuple[list[str], bool]:
        """
        Donne les lignes du titre, et indique si elles tiennent dans le billet.

        Les mesures se font en gras : le titre garde ainsi les mêmes lignes quand
        le billet est choisi.
        """

        place = self._zone_titre(talon)
        fonte = police(self.font(), taille, QFont.Weight.DemiBold)
        mesure = QFontMetricsF(fonte)
        lignes = couper_en_lignes(self.text(), fonte, place.width())
        largeur = max(map(mesure.horizontalAdvance, lignes), default=0)
        hauteur = (len(lignes) + self.INTERLIGNES_VIDES) * mesure.height()
        return lignes, largeur <= place.width() and hauteur <= place.height()

    def taille_titre(self, talon: float) -> int:
        """Plus grande police avec laquelle le titre tient dans le billet."""

        for taille in self.TAILLES_POLICE:
            if self._couper_titre(talon, taille)[1]:
                break
        return taille

    def accorder(self, talon: float, taille: int):
        """Reçoit la largeur du talon et la police communes à tous les billets."""

        self._image = None
        self._lignes = self._couper_titre(talon, taille)[0]

    # 3.4 -- Dessin ------------------------------------------------------------

    def _brosse_vignette(self, talon: QRectF) -> QBrush:
        """Remplit le talon avec le décor de la page, agrandi au survol."""

        ratio = self.devicePixelRatioF()
        if self._image is None or self._ratio != ratio:
            self._image = creer_image(
                self.vignette, talon.width(), talon.height(), ratio
            )
            self._ratio = ratio

        # L'image est réduite ici : sur un écran agrandi, Qt réduirait aussi le
        # déplacement de la brosse, et le dessin serait décalé.
        zoom = 1 + self.ZOOM_SURVOL * self._survol.valeur
        brosse = QBrush(self._image)
        brosse.setTransform(
            QTransform()
            .translate(talon.center().x(), talon.center().y())
            .scale(zoom, zoom)
            .translate(-talon.width() / 2, -talon.height() / 2)
            .scale(1 / ratio, 1 / ratio)
        )
        return brosse

    def paintEvent(self, event):
        """Dessine le billet, son talon illustré et son titre."""

        glisse = self._glisse.valeur
        survol = self._survol.valeur
        contour, fond, _ = couleurs_pastille(self.couleurs, self.text())

        zone = self._zone_billet()
        zone.translate(glisse * (MARGE + DEPASSEMENT), 0)
        largeur_talon, taille = self.carnet.accord()
        talon = QRectF(zone.left(), zone.top(), largeur_talon, zone.height())
        papier = melanger(
            self.couleurs["fond"], self.couleurs["fond_doux"], survol * (1 - glisse)
        )

        painter = QPainter(self)
        painter.setRenderHints(
            QPainter.RenderHint.Antialiasing | QPainter.RenderHint.SmoothPixmapTransform
        )
        dessiner_billet(
            painter,
            zone,
            largeur_talon,
            {
                "papier": melanger(papier, fond, 0.34 * glisse),
                "talon": self._brosse_vignette(talon),
                "perforation": self.couleurs["fond"],
                "bord": self.couleurs["bord"],
                "bord_survol": self.couleurs["accent_doux"],
            },
            survol=self.underMouse(),
        )

        # -- Contour du billet choisi --------------------------------------------
        painter.setBrush(Qt.BrushStyle.NoBrush)
        billet = contour_billet(zone, talon.right())
        if glisse > 0:
            encre = QColor(contour)
            encre.setAlphaF(glisse)
            painter.setPen(QPen(encre, 2.2))
            painter.drawPath(billet)
        if self.hasFocus() and self._au_clavier:
            painter.setPen(QPen(self.couleurs["texte"], 1.2, Qt.PenStyle.DotLine))
            painter.drawRoundedRect(zone.adjusted(largeur_talon + 4, 4, -4, -4), 6, 6)

        # -- Titre ---------------------------------------------------------------
        place = self._zone_titre(largeur_talon)
        place.moveLeft(zone.left() + largeur_talon + 11)
        fonte = police(
            self.font(),
            taille,
            QFont.Weight.DemiBold if self.isChecked() else QFont.Weight.Normal,
        )
        interligne = QFontMetricsF(fonte).height()
        y = place.center().y() - interligne * len(self._lignes) / 2
        painter.setFont(fonte)
        painter.setPen(self.couleurs["texte"])
        for i, ligne in enumerate(self._lignes):
            painter.drawText(
                QRectF(place.left(), y + i * interligne, place.width() + 9, interligne),
                int(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter),
                ligne,
            )
        painter.end()


# 4 -- Carnet ------------------------------------------------------------------


class CarnetNav(QWidget):
    """Carnet qui range les billets des pages ; un seul est choisi à la fois."""

    RAYON = 11
    LARGEURS = (240, 272)  # la plus petite, puis la plus grande

    def __init__(self, parent=None):

        super().__init__(parent)
        self.couleurs = couleurs_onglet(style=1)
        self._accord = None
        self.setMinimumWidth(self.LARGEURS[0])
        self.setMaximumWidth(self.LARGEURS[1])

        self.groupe = QButtonGroup(self)
        self.groupe.setExclusive(True)

        self.colonne = QVBoxLayout(self)
        self.colonne.setContentsMargins(0, MARGE + 1, 0, MARGE + 1)
        self.colonne.setSpacing(4)

    def ajouter_billet(self, vignette: Callable) -> BilletNav:
        """Ajoute le billet d'une page sous les précédents."""

        billet = BilletNav(vignette, self.couleurs, carnet=self)
        self.groupe.addButton(billet)
        self.colonne.addWidget(billet)
        return billet

    def desaccorder(self):
        """Un titre ou une taille a changé : tout sera mesuré au prochain dessin."""

        self._accord = None
        for billet in self.groupe.buttons():
            billet.update()

    def accord(self) -> tuple[float, int]:
        """Largeur du talon et taille du titre, les mêmes pour tous les billets."""

        if self._accord is None:
            billets = self.groupe.buttons()
            talon = min(billet.largeur_talon() for billet in billets)
            taille = min(billet.taille_titre(talon) for billet in billets)
            for billet in billets:
                billet.accorder(talon, taille)
            self._accord = talon, taille
        return self._accord

    def set_couleurs(self, couleurs: dict):
        """Applique les couleurs renvoyées par ``couleurs_onglet``."""

        self.couleurs = couleurs
        for billet in self.groupe.buttons():
            billet.set_couleurs(couleurs)
        self.update()

    def paintEvent(self, event):
        """Dessine le carnet, moins large que les billets qui en sortent."""

        zone = QRectF(self.rect()).adjusted(1, 1, -1 - DEPASSEMENT, -3)
        carnet = QPainterPath()
        carnet.addRoundedRect(zone, self.RAYON, self.RAYON)

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.fillPath(carnet.translated(0, 1.8), QColor(30, 35, 70, 22))
        painter.fillPath(carnet, self.couleurs["panneau"])
        painter.setPen(QPen(self.couleurs["bord"], 1))
        painter.drawPath(carnet)
        painter.end()
