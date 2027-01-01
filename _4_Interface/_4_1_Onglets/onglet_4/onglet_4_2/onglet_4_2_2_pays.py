################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_2                                #
# Onglet 4.2.2 – Classement des pays visités                                   #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from math import ceil, cos, radians

from PyQt6.QtCore import (
    Qt,
    QEasingCurve,
    QPointF,
    QRectF,
    QSize,
    QTimer,
    QVariantAnimation,
)
from PyQt6.QtGui import QColor, QPainter, QPen, QPixmap
from PyQt6.QtWidgets import QApplication, QDialog, QSizePolicy, QVBoxLayout, QWidget

from _0_Utilitaires._0_02_couleurs import degrade
from _0_Utilitaires._0_03_fonctions_pyqt6 import ajuster_fenetre_a_ecran
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_2.onglet_4_2_5_decor import (
    BLEU,
    IVOIRE_BAS,
    IVOIRE_HAUT,
    LISSAGE,
    OR,
    OR_SOMBRE,
    boiserie,
    dessiner_illustration,
    ecrire,
    graver,
)
from _4_Interface._4_4_Icones_pays._4_4_000_charger_icone_pays import FOND_TOILE

# Les cartels reprennent l'ivoire et l'or de la galerie, en plus discret.
BORD_CARTE = QColor("#D9C48F")
FILET_CARTE = QColor("#EADDBB")
PISTE = QColor("#E9DFC8")
SEPIA = QColor("#3A2C14")


# 1 -- Fenêtre d'affichage agrandi de l'illustration ---------------------------


class FenetreIllustrationPays(QDialog):
    """Fenêtre indépendante affichant l'illustration d'un pays en grand."""

    def __init__(
        self,
        nom_pays: str,
        fonction_icone,
        parent=None,
        pct_visible=None,
        seed_masquage: str = "",
    ):
        super().__init__(parent)
        self.nom_pays = nom_pays
        self.fonction_icone = fonction_icone
        self.pct_visible = pct_visible
        self.seed_masquage = str(seed_masquage)

        self.setWindowTitle(f"Illustration — {nom_pays}")
        self.setWindowFlags(
            Qt.WindowType.Window
            | Qt.WindowType.WindowCloseButtonHint
            | Qt.WindowType.WindowMinMaxButtonsHint
        )
        self.setMinimumSize(300, 320)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        self.illustration = QWidgetIllustration(
            nom_pays,
            fonction_icone,
            self,
            pct_visible=pct_visible,
            seed_masquage=self.seed_masquage,
        )
        layout.addWidget(self.illustration)

        ajuster_fenetre_a_ecran(self, 640, 700, parent=parent)


## 1.1 -- Widget de dessin de la grande illustration ---------------------------


class QWidgetIllustration(QWidget):
    """Dessine l'illustration agrandie dans un cadre carré."""

    def __init__(
        self,
        nom_pays,
        fonction_icone,
        parent=None,
        pct_visible=None,
        seed_masquage: str = "",
    ):
        super().__init__(parent)
        self.nom_pays = nom_pays
        self.fonction_icone = fonction_icone
        self.pct_visible = pct_visible
        self.seed_masquage = str(seed_masquage)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHints(LISSAGE)
        w, h = float(self.width()), float(self.height())

        painter.setPen(QPen(BORD_CARTE, 1))
        painter.setBrush(
            degrade(QPointF(0, 0), QPointF(0, h), (0.0, IVOIRE_HAUT), (1.0, IVOIRE_BAS))
        )
        painter.drawRoundedRect(QRectF(0.5, 0.5, w - 1, h - 1), 9, 9)

        marge = min(w, h) * 0.04
        hauteur_nom = min(h * 0.11, 80)
        taille = max(10.0, min(w - 2 * marge, h - 2 * marge - hauteur_nom))
        cadre = QRectF((w - taille) / 2, (h - hauteur_nom - taille) / 2, taille, taille)

        painter.setPen(QPen(OR, 1.5))
        painter.setBrush(FOND_TOILE)
        painter.drawRect(cadre)
        dessiner_illustration(
            painter,
            cadre.adjusted(3, 3, -3, -3),
            self.fonction_icone,
            pct_visible=self.pct_visible,
            seed_masquage=self.seed_masquage,
        )

        ecrire(
            painter,
            QRectF(marge, cadre.bottom(), w - 2 * marge, h - cadre.bottom()),
            self.nom_pays,
            hauteur_nom * 0.5,
            BLEU,
            minimum=10,
            lignes=True,
        )


# 2 -- Carte d'un pays du classement -------------------------------------------


class CarteClassementPays(QWidget):
    """Cartel d'une ligne du classement (hors podium).

    Face avant : rang en médaillon, nom, pourcentage et barre de progression.
    Face arrière : illustration et nom du pays. Si masquer_partie_non_visitee
    est activé, seule la proportion visitée de l'illustration reste visible,
    sous forme d'une mosaïque aléatoire propre au pays.

    Survol : retournement vers l'illustration. Clic : verrouillage, puis
    retour automatique après duree_affichage_icone secondes. Double-clic :
    illustration en grand.
    """

    def __init__(
        self,
        classement: str,
        nom_pays: str,
        pct: float,
        pct_label: str,
        parent=None,
        fonction_icone=None,
        autoriser_rotation: bool = True,
        duree_affichage_icone: float | None = 5.0,
        masquer_partie_non_visitee: bool = False,
    ) -> None:
        super().__init__(parent)

        self.classement = str(classement)
        self.nom_pays = str(nom_pays)
        self.pct_label = str(pct_label)
        self.fonction_icone = fonction_icone
        self.autoriser_rotation = bool(
            autoriser_rotation and fonction_icone is not None
        )
        self.duree_affichage_icone = duree_affichage_icone
        self.masquer_partie_non_visitee = bool(masquer_partie_non_visitee)
        # Le nom du pays sert de graine : la mosaïque reste identique entre
        # les rafraîchissements, les cartes et la fenêtre agrandie.
        self._seed_masquage = self.nom_pays

        self._angle_rotation = 0.0
        self._retour_verrouille = False
        self._pct_valeur = max(min(float(pct), 1.0), 0.0)
        self._fenetre_illustration = None
        self._images_faces = {}  # False : avant, True : arrière

        self.setMinimumSize(80, 108)
        self.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        if self.autoriser_rotation:
            self.setCursor(Qt.CursorShape.PointingHandCursor)

        self._animation_rotation = QVariantAnimation(self)
        self._animation_rotation.setDuration(400)
        self._animation_rotation.setEasingCurve(QEasingCurve.Type.InOutCubic)
        self._animation_rotation.valueChanged.connect(self._actualiser_angle)

        self._minuteur_retour = QTimer(self)
        self._minuteur_retour.setSingleShot(True)
        self._minuteur_retour.timeout.connect(self._retourner_face_avant)

        # Le simple clic est différé pour le distinguer du double-clic.
        self._minuteur_clic = QTimer(self)
        self._minuteur_clic.setSingleShot(True)
        self._minuteur_clic.setInterval(QApplication.doubleClickInterval())
        self._minuteur_clic.timeout.connect(self._traiter_clic_simple)

    # 2.1 -- Animation ---------------------------------------------------------

    def _actualiser_angle(self, valeur):
        """Affiche la carte à l'angle donné par l'animation."""
        if valeur is not None:
            self._angle_rotation = float(valeur)
            self.update()

    def _animer_rotation(self, angle_cible: float):
        """Fait tourner la carte vers l'angle voulu."""
        # Repart de l'angle affiché : aucun saut si l'on bouge en cours de route.
        self._animation_rotation.stop()
        self._animation_rotation.setStartValue(self._angle_rotation)
        self._animation_rotation.setEndValue(float(angle_cible))
        self._animation_rotation.start()

    def _retourner_face_avant(self):
        self._retour_verrouille = False
        self._animer_rotation(0)

    def _demarrer_minuteur_retour(self):
        """Programme le retour de la carte sur sa face avant."""
        self._minuteur_retour.stop()
        if self.duree_affichage_icone is not None:
            self._minuteur_retour.start(max(0, int(self.duree_affichage_icone * 1000)))

    # 2.2 -- Souris ------------------------------------------------------------

    def enterEvent(self, event):
        if self.autoriser_rotation and not self._retour_verrouille:
            self._animer_rotation(180)
        super().enterEvent(event)

    def leaveEvent(self, event):
        if self.autoriser_rotation and not self._retour_verrouille:
            self._animer_rotation(0)
        super().leaveEvent(event)

    def mousePressEvent(self, event):
        if self.autoriser_rotation and event.button() == Qt.MouseButton.LeftButton:
            self._minuteur_clic.start()
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseDoubleClickEvent(self, event):
        if self.autoriser_rotation and event.button() == Qt.MouseButton.LeftButton:
            self._minuteur_clic.stop()
            self._minuteur_retour.stop()
            self._ouvrir_illustration_agrandie()
            event.accept()
            return
        super().mouseDoubleClickEvent(event)

    def _traiter_clic_simple(self):
        """Retourne la carte, ou la remet sur sa face avant."""

        self._retour_verrouille = not self._retour_verrouille
        if self._retour_verrouille:
            self._animer_rotation(180)
            self._demarrer_minuteur_retour()
        else:
            self._minuteur_retour.stop()
            self._animer_rotation(0)

    def _ouvrir_illustration_agrandie(self):
        """Ouvre le dessin du pays en grand, ou ramène sa fenêtre au premier plan."""

        self._retour_verrouille = True
        self._animer_rotation(180)

        if (
            self._fenetre_illustration is not None
            and self._fenetre_illustration.isVisible()
        ):
            self._fenetre_illustration.raise_()
            self._fenetre_illustration.activateWindow()
            return

        self._fenetre_illustration = FenetreIllustrationPays(
            self.nom_pays,
            self.fonction_icone,
            parent=self.window(),
            pct_visible=(self._pct_valeur if self.masquer_partie_non_visitee else None),
            seed_masquage=self._seed_masquage,
        )
        self._fenetre_illustration.finished.connect(
            lambda _: setattr(self, "_fenetre_illustration", None)
        )
        self._fenetre_illustration.show()

    # 2.3 -- Dessin ------------------------------------------------------------

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHints(LISSAGE)

        # Largeur réduite autour du centre : effet de retournement.
        if self._angle_rotation:
            centre = self.width() / 2
            painter.translate(centre, 0)
            painter.scale(max(0.015, abs(cos(radians(self._angle_rotation)))), 1)
            painter.translate(-centre, 0)
        painter.drawPixmap(0, 0, self._image_face(self._angle_rotation >= 90))

    def _image_face(self, arriere):
        """Image d'une face, gardée pour un défilement et une rotation fluides."""
        ratio = self.devicePixelRatioF()
        w, h = self.width(), self.height()
        taille = QSize(ceil(w * ratio), ceil(h * ratio))
        image = self._images_faces.get(arriere)
        if image is None or image.size() != taille:
            image = QPixmap(taille)
            image.setDevicePixelRatio(ratio)
            image.fill(Qt.GlobalColor.transparent)
            painter = QPainter(image)
            painter.setRenderHints(LISSAGE)
            dessiner = (
                self._dessiner_face_arriere if arriere else self._dessiner_face_avant
            )
            dessiner(painter, float(w), float(h))
            painter.end()
            self._images_faces[arriere] = image
        return image

    @staticmethod
    def _dessiner_plaque(painter, rect):
        """Plaque ivoire à double filet doré, comme sous les tableaux."""
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(90, 70, 30, 30))
        painter.drawPath(boiserie(rect.translated(0, 1.6), 6))
        painter.setPen(QPen(BORD_CARTE, 1.2))
        painter.setBrush(
            degrade(
                rect.topLeft(), rect.bottomLeft(), (0.0, IVOIRE_HAUT), (1.0, "#FBF5E6")
            )
        )
        painter.drawPath(boiserie(rect, 6))
        painter.setPen(QPen(FILET_CARTE, 0.8))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(boiserie(rect.adjusted(3, 3, -3, -3), 5))

    def _dessiner_face_avant(self, painter, w, h):
        """Dessine le rang, le nom du pays et sa part visitée."""

        rayon = 12.5
        centre = QPointF(w / 2, rayon + 1)
        plaque = QRectF(1, centre.y(), w - 2, h - centre.y() - 3)
        self._dessiner_plaque(painter, plaque)

        # Rang dans un médaillon posé à cheval sur le haut de la plaque
        painter.setPen(QPen(OR, 1.3))
        painter.setBrush(IVOIRE_HAUT)
        painter.drawEllipse(centre, rayon, rayon)
        painter.setPen(QPen(FILET_CARTE, 0.8))
        painter.drawEllipse(centre, rayon - 2.4, rayon - 2.4)
        graver(
            painter,
            centre,
            self.classement.rstrip("."),
            16,
            OR_SOMBRE,
            largeur_max=rayon * 1.25,
        )

        # Nom, sur plusieurs lignes si besoin
        ecrire(
            painter,
            QRectF(8, centre.y() + rayon + 1, w - 16, h - centre.y() - rayon - 39),
            self.nom_pays,
            18,
            SEPIA,
            lignes=True,
        )

        # Pourcentage, puis barre de progression
        ecrire(painter, QRectF(8, h - 38, w - 16, 18), self.pct_label, 16, OR_SOMBRE)
        largeur = min(w - 32, 130)
        barre = QRectF((w - largeur) / 2, h - 17, largeur, 4)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(PISTE)
        painter.drawRoundedRect(barre, 2, 2)
        if self._pct_valeur > 0:
            barre.setWidth(max(4.0, barre.width() * self._pct_valeur))
            painter.setBrush(OR)
            painter.drawRoundedRect(barre, 2, 2)

    def _dessiner_face_arriere(self, painter, w, h):
        """Dessine l'illustration du pays."""

        self._dessiner_plaque(painter, QRectF(1, 1, w - 2, h - 4))

        cote = min(w - 20, h - 33)
        cadre = QRectF((w - cote) / 2, 8, cote, cote)
        painter.setPen(QPen(OR, 1))
        painter.setBrush(FOND_TOILE)
        painter.drawRect(cadre)
        dessiner_illustration(
            painter,
            cadre.adjusted(1, 1, -1, -1),
            self.fonction_icone,
            pct_visible=(self._pct_valeur if self.masquer_partie_non_visitee else None),
            seed_masquage=self._seed_masquage,
        )

        ecrire(
            painter,
            QRectF(8, cadre.bottom() + 1, w - 16, h - cadre.bottom() - 9),
            self.nom_pays,
            14,
            SEPIA,
            minimum=9,
        )
