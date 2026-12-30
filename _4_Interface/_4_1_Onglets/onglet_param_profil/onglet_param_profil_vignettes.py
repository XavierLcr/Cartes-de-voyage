################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_param_profil/                               #
# Vignettes animées du suivi de la progression                                 #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from typing import Callable

from PyQt6.QtCore import QEasingCurve, QPointF, QRectF, Qt, QTimer, QVariantAnimation
from PyQt6.QtGui import (
    QColor,
    QFont,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
    QPolygonF,
)
from PyQt6.QtWidgets import QAbstractButton, QSizePolicy, QWidget

from _4_Interface._4_1_Onglets.onglet_2.onglet_2_dessin import (
    couleurs_pastille,
    dessiner_coche,
    ecrire,
    melanger,
    police,
)

# Hauteur d'image pour laquelle les détails des décors ont été dessinés, et plus
# grand agrandissement dans une fenêtre très haute
HAUTEUR_DECOR = 134
ECHELLE_DECOR_MAX = 2.0


# 1 -- Décors ------------------------------------------------------------------


def dessiner_carte_marine(painter: QPainter, zone: QRectF, couleurs: dict):
    """Fond de la barre : méridiens, parallèles et rose des vents, au trait."""

    trait = melanger(couleurs["fond_doux"], couleurs["accent"], 0.24)
    echelle = min(ECHELLE_DECOR_MAX, zone.height() / HAUTEUR_DECOR)
    centre = QPointF(zone.center().x(), zone.top() - zone.height() * 1.4)

    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(QPen(trait, 1))
    for k in range(6):
        rayon = zone.height() * (1.55 + 0.21 * k)
        painter.drawEllipse(centre, rayon, rayon)
    for k in range(-6, 7):
        painter.save()
        painter.translate(centre)
        painter.rotate(k * 7.5)
        painter.drawLine(
            QPointF(0, zone.height() * 1.3), QPointF(0, zone.height() * 2.8)
        )
        painter.restore()

    # -- Rose des vents, dans le coin en bas à droite ----------------------------
    painter.save()
    painter.translate(zone.right() - 24 * echelle, zone.bottom() - 18 * echelle)
    painter.scale(echelle, echelle)
    painter.setPen(QPen(trait, 1.2))
    painter.setBrush(couleurs["fond_doux"])
    painter.drawEllipse(QPointF(0, 0), 10, 10)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(melanger(couleurs["fond_doux"], couleurs["accent"], 0.45))
    for rayon, angle in ((8.0, 45), (14.0, 0)):
        painter.save()
        painter.rotate(angle)
        for _ in range(4):
            painter.drawPolygon(
                QPolygonF([QPointF(-2, -2), QPointF(0, -rayon), QPointF(2, -2)])
            )
            painter.rotate(90)
        painter.restore()
    painter.restore()


def dessiner_ciel(painter: QPainter, zone: QRectF, couleurs: dict):
    """Fond du billet d'avion : un ciel et ses nuages, clair ou de nuit."""

    sombre = couleurs["sombre"]
    ciel = QLinearGradient(zone.topLeft(), zone.bottomLeft())
    ciel.setColorAt(0.0, QColor("#1C2C4A" if sombre else "#BFDDF6"))
    ciel.setColorAt(1.0, QColor("#33466C" if sombre else "#E9F4FD"))
    painter.fillRect(zone, ciel)

    painter.setPen(Qt.PenStyle.NoPen)
    if sombre:
        painter.setBrush(QColor(255, 255, 255, 130))
        for x, y, r in (
            (0.08, 0.10, 0.9),
            (0.34, 0.06, 0.7),
            (0.47, 0.13, 1.0),
            (0.71, 0.05, 0.8),
            (0.93, 0.12, 0.9),
            (0.03, 0.72, 0.7),
            (0.97, 0.66, 0.8),
        ):
            painter.drawEllipse(
                QPointF(zone.width() * x, zone.top() + zone.height() * y), r, r
            )

    # Chaque nuage est fait de quelques bosses posées sur une base plate.
    echelle = min(ECHELLE_DECOR_MAX, zone.height() / HAUTEUR_DECOR)
    painter.setBrush(QColor(255, 255, 255, 34 if sombre else 235))
    for x, y, taille in ((0.16, 0.17, 1.0), (0.80, 0.12, 0.75), (0.58, 0.97, 1.25)):
        taille *= echelle
        base = QPointF(zone.width() * x, zone.top() + zone.height() * y)
        nuage = QPainterPath()
        nuage.setFillRule(Qt.FillRule.WindingFill)
        for dx, dy, rayon in ((-15, 0, 6), (-5, -4, 9), (7, -2, 7.5), (16, 1, 5)):
            nuage.addEllipse(
                base + QPointF(dx, dy) * taille, rayon * taille, rayon * taille
            )
        nuage.addRect(QRectF(base.x() - 17 * taille, base.y(), 35 * taille, 5 * taille))
        painter.save()
        painter.setClipRect(
            QRectF(
                0,
                zone.top() - 20,
                zone.width(),
                base.y() + 5 * taille - zone.top() + 20,
            ),
            Qt.ClipOperation.IntersectClip,
        )
        painter.drawPath(nuage)
        painter.restore()


# 2 -- Vignette ----------------------------------------------------------------


class Vignette(QAbstractButton):
    """
    Choix illustré par une vraie animation, avec son nom en dessous.

    L'animation reste cachée : la vignette en affiche une photo, renouvelée en
    continu tant que la souris est dessus. Elle se prépare avec `preparer`, une
    fois l'onglet affiché, car la première image demande un petit moment.
    """

    HAUTEUR_NOM = 30
    HAUTEUR_IMAGE_MIN = 90
    MARGE = 14
    RAYON = 10

    INTERVALLE_IMAGES = 16  # en millisecondes
    DUREE_APPARITION = 260
    ATTENTE_TAILLE = 120  # délai avant de refaire l'image, après un agrandissement

    def __init__(
        self,
        clef: str,
        creer_animation: Callable[[int, int], QWidget],
        couleurs: dict,
        decor: Callable | None = None,
        parent=None,
    ):
        """
        clef : nom de l'animation, qui fixe sa couleur avec le thème des cartes.
        creer_animation : fonction qui crée l'animation, déjà en route, à partir de
            la largeur et de la hauteur disponibles.
        decor : fonction qui dessine ce qu'il y a derrière l'animation, posée alors
            au centre. Sans décor, l'animation couvre toute l'image.
        """

        super().__init__(parent)
        self.clef = clef
        self.creer_animation = creer_animation
        self.couleurs = couleurs
        self.decor = decor

        self.animation = None
        self.image = QPixmap()
        self.a_jour = False
        self._au_clavier = False

        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Expanding)
        self.setMinimumSize(190, self.HAUTEUR_IMAGE_MIN + self.HAUTEUR_NOM)

        self._horloge = QTimer(self, interval=self.INTERVALLE_IMAGES)
        self._horloge.setTimerType(Qt.TimerType.PreciseTimer)
        self._horloge.timeout.connect(self._photographier)

        self._attente = QTimer(
            self, singleShot=True, interval=self.ATTENTE_TAILLE, timeout=self.preparer
        )

        self._apparition = QVariantAnimation(self)
        self._apparition.setDuration(self.DUREE_APPARITION)
        self._apparition.setStartValue(0.0)
        self._apparition.setEndValue(1.0)
        self._apparition.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._apparition.valueChanged.connect(lambda _: self.update())

    # 2.1 -- Préparation de l'image --------------------------------------------

    def _zone_image(self) -> QRectF:
        """Partie de la vignette réservée à l'image."""

        return QRectF(0, 0, self.width(), self.height() - self.HAUTEUR_NOM)

    def preparer(self):
        """Crée l'animation si besoin, à la bonne taille, et la photographie."""

        zone = self._zone_image()
        marge = self.MARGE if self.decor else 0
        largeur, hauteur = int(zone.width()) - 2 * marge, int(zone.height())

        if self.animation is None:
            self.animation = self.creer_animation(largeur, hauteur)
            self.animation.setParent(self)
            # Sans cela, la photo garderait un fond blanc autour de l'animation.
            self.animation.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
            self.animation.hide()

        # L'animation garde sa hauteur, fixe pour certaines et minimale pour d'autres.
        self.animation.resize(largeur, hauteur)
        self.a_jour = True

        premiere = self.image.isNull()
        self._photographier()
        if premiere:
            self._apparition.start()

        # La souris attendait peut-être déjà sur la vignette.
        if self.underMouse():
            self._animer()

    def renouveler(self):
        """Oublie l'animation, à refaire avec la langue ou le style du moment."""

        self._arreter()
        if self.animation is not None:
            self.animation.deleteLater()
        self.animation = None
        self.a_jour = False

    def _photographier(self):
        """Remplace l'image par l'état du moment de l'animation."""

        self.image = self.animation.grab()
        self.update()

    # 2.2 -- Mouvement ---------------------------------------------------------

    def _animer(self):

        if self.a_jour and not self._horloge.isActive():
            self.animation.demarrer()
            self._horloge.start()

    def _arreter(self):
        """Fige la vignette sur sa dernière image."""

        self._horloge.stop()
        if self.animation is not None:
            self.animation.arreter()

    def enterEvent(self, event):
        """Lance l'animation quand la souris arrive."""

        self._animer()
        self.update()
        super().enterEvent(event)

    def leaveEvent(self, event):
        """Met l'animation en pause quand la souris repart."""

        self._arreter()
        self.update()
        super().leaveEvent(event)

    def hideEvent(self, event):
        """Rien ne tourne quand l'onglet est caché."""

        self._arreter()
        super().hideEvent(event)

    def resizeEvent(self, event):
        """Refait l'image une fois la nouvelle taille stable."""

        super().resizeEvent(event)
        if self.a_jour:
            self._arreter()
            self._attente.start()

    # 2.3 -- Clavier -----------------------------------------------------------

    def focusInEvent(self, event):
        """Le repère du clavier ne s'affiche pas après un simple clic."""

        self._au_clavier = event.reason() in (
            Qt.FocusReason.TabFocusReason,
            Qt.FocusReason.BacktabFocusReason,
        )
        super().focusInEvent(event)

    def keyPressEvent(self, event):
        """Les flèches passent d'une vignette à l'autre, que l'on choisit ainsi."""

        self._au_clavier = True
        super().keyPressEvent(event)
        self.update()

    # 2.4 -- Dessin ------------------------------------------------------------

    def set_couleurs(self, couleurs: dict):
        """Applique les couleurs renvoyées par ``couleurs_onglet``."""

        self.couleurs = couleurs
        self.update()

    def _dessiner_image(self, painter: QPainter, zone: QRectF):
        """Pose la photo au centre, ou sur toute la zone."""

        painter.fillRect(zone, self.couleurs["fond_doux"])
        if self.decor is not None:
            self.decor(painter, zone, self.couleurs)
        if self.image.isNull():
            return

        painter.setOpacity(self._apparition.currentValue() or 0.0)
        taille = self.image.deviceIndependentSize()
        x = zone.center().x() - taille.width() / 2
        y = zone.center().y() - taille.height() / 2
        if self.decor is None:
            # Trop haute, l'image perd surtout de l'herbe, en bas.
            y = min(0.0, (zone.height() - taille.height()) * 0.25)
        painter.drawPixmap(QPointF(x, y), self.image)
        painter.setOpacity(1.0)

    def paintEvent(self, event):
        """Dessine l'image, le nom et le contour."""

        choisie = self.isChecked()
        survolee = self.underMouse()
        contour, fond, texte = couleurs_pastille(self.couleurs, self.clef)

        zone = QRectF(self.rect()).adjusted(1.5, 1.5, -1.5, -1.5)
        carte = QPainterPath()
        carte.addRoundedRect(zone, self.RAYON, self.RAYON)
        zone_image = self._zone_image()

        painter = QPainter(self)
        painter.setRenderHints(
            QPainter.RenderHint.Antialiasing | QPainter.RenderHint.SmoothPixmapTransform
        )

        # -- Image et bandeau du nom ---------------------------------------------
        painter.save()
        painter.setClipPath(carte)
        self._dessiner_image(painter, zone_image)
        bandeau = QRectF(0, zone_image.bottom(), self.width(), self.HAUTEUR_NOM)
        painter.fillRect(
            bandeau,
            (
                melanger(self.couleurs["fond"], fond, 0.34)
                if choisie
                else self.couleurs["fond_doux" if survolee else "fond"]
            ),
        )
        painter.setPen(QPen(self.couleurs["bord"], 1))
        painter.drawLine(bandeau.topLeft(), bandeau.topRight())
        painter.restore()

        # -- Rond de sélection et nom --------------------------------------------
        centre = QPointF(20, bandeau.center().y() - 1)
        painter.setPen(QPen(contour if choisie else self.couleurs["texte_doux"], 1.4))
        painter.setBrush(fond if choisie else self.couleurs["fond"])
        painter.drawEllipse(centre, 7.5, 7.5)
        if choisie:
            dessiner_coche(
                painter, QRectF(centre.x() - 6.5, centre.y() - 6.5, 13, 13), texte
            )
        ecrire(
            painter,
            QRectF(35, centre.y() - 12, self.width() - 45, 24),
            self.text(),
            police(
                self.font(),
                13,
                QFont.Weight.DemiBold if choisie else QFont.Weight.Normal,
            ),
            self.couleurs["texte"],
        )

        # -- Contour, et repère du clavier ---------------------------------------
        painter.setBrush(Qt.BrushStyle.NoBrush)
        if choisie:
            painter.setPen(QPen(contour, 2.4))
        elif survolee:
            painter.setPen(QPen(self.couleurs["accent_doux"], 1.6))
        else:
            painter.setPen(QPen(self.couleurs["bord"], 1))
        painter.drawPath(carte)
        if self.hasFocus() and self._au_clavier:
            painter.setPen(QPen(self.couleurs["texte"], 1.2, Qt.PenStyle.DotLine))
            painter.drawRoundedRect(zone.adjusted(4, 4, -4, -4), 7, 7)
        painter.end()
