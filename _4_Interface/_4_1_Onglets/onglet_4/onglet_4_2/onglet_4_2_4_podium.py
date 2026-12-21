################################################################################
# Projet de cartes de voyage
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_2
# Onglet 4.2.4 – Podium des trois pays les plus visités
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from math import cos, radians

from PyQt6.QtWidgets import QWidget, QDialog, QVBoxLayout, QApplication, QSizePolicy
from PyQt6.QtCore import (
    Qt,
    QRectF,
    QPointF,
    QSize,
    QTimer,
    QVariantAnimation,
    QEasingCurve,
)
from PyQt6.QtGui import (
    QPainter,
    QColor,
    QFont,
    QFontMetricsF,
    QPen,
    QLinearGradient,
    QPainterPath,
)

from _4_Interface._4_1_Onglets.onglet_4.onglet_4_2.onglet_4_2_3_top_pays_dessin import (
    TableauPays,
)

# Tout est dessiné sur une toile fixe, puis mis à l'échelle d'un seul bloc :
# les alignements restent identiques quelle que soit la taille du widget.
LARGEUR, HAUTEUR = 480, 350
TAILLE_MAX = 440  # largeur maximale du podium dans l'onglet, à ajuster
BASE_Y = 304  # ligne de sol commune
CENTRES_X = (100, 240, 380)  # colonnes : 2e, 1er, 3e
COLONNE = {2: 0, 1: 1, 3: 2}
HAUTEURS = {1: 136, 2: 114, 3: 92}
OR = QColor("#C9A24B")
OR_CLAIR = QColor("#F3DC9A")
OR_SOMBRE = QColor("#8C6A24")
FOND_HAUT = QColor("#FFFEFA")  # blanc crème
FOND_BAS = QColor("#F6EFDD")  # ivoire
BLEU = QColor("#24386B")
ENCRE = QColor("#3A2C14")
MARBRES = {  # (clair, ombré)
    1: (QColor("#FFF6D8"), QColor("#DDBB66")),
    2: (QColor("#FBF8F1"), QColor("#C9C6C4")),
    3: (QColor("#F8E3D6"), QColor("#C98F7C")),
}
CHIFFRES = {1: "I", 2: "II", 3: "III"}


def boiserie(rect, r):
    """Contour aux angles creusés, comme un panneau de boiserie."""
    g, h, d, b = rect.left(), rect.top(), rect.right(), rect.bottom()
    p = QPainterPath()
    p.moveTo(g + r, h)
    p.lineTo(d - r, h)
    p.quadTo(d - r, h + r, d, h + r)
    p.lineTo(d, b - r)
    p.quadTo(d - r, b - r, d - r, b)
    p.lineTo(g + r, b)
    p.quadTo(g + r, b - r, g, b - r)
    p.lineTo(g, h + r)
    p.quadTo(g + r, h + r, g + r, h)
    return p


# 1 -- Widget principal --------------------------------------------------------


class Podium(QWidget):
    """Podium recto-verso des trois pays les plus visités.

    Clic : retourne la carte. Double-clic : l'agrandit.
    Les drapeaux n'apparaissent qu'au verso.
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(260, 190)
        self.setMaximumSize(TAILLE_MAX, TAILLE_MAX * HAUTEUR // LARGEUR)
        self.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        self._donnees = []
        self._chemins_drapeaux = {}
        self._tableaux_verso = []
        self._fenetre_agrandie = False

        self._angle = 0.0  # 0° = recto, 180° = verso
        self._angle_cible = 0.0
        self._animation = QVariantAnimation(self)
        self._animation.setDuration(520)
        self._animation.setEasingCurve(QEasingCurve.Type.InOutCubic)
        self._animation.valueChanged.connect(self._actualiser_angle)

        # Le clic simple est différé pour le distinguer du double-clic.
        self._timer_clic = QTimer(self)
        self._timer_clic.setSingleShot(True)
        self._timer_clic.setInterval(QApplication.doubleClickInterval())
        self._timer_clic.timeout.connect(self.retourner)

    # -- API publique -----------------------------------------------------

    def set_donnees(self, donnees, chemins_drapeaux=None):
        """donnees : dictionnaires avec nom_pays et pct_superficie_pays."""
        self._donnees = sorted(donnees or [], key=self._pourcentage, reverse=True)[:3]
        self._chemins_drapeaux = chemins_drapeaux or {}
        tableaux = {}

        for rang, pays in enumerate(self._donnees, start=1):
            nom = str(pays.get("nom_pays", ""))
            chemin = self._chemins_drapeaux.get(nom) or pays.get("chemin_drapeau")
            tableaux[rang] = TableauPays(pays, rang=rang, chemin_drapeau=chemin)

        self._tableaux_verso = [(r, tableaux[r]) for r in (2, 1, 3) if r in tableaux]
        self.update()

    def retourner(self):
        self._angle_cible = 0.0 if self._angle_cible else 180.0
        self._animer()

    def copier_etat(self, source):
        """Reprend les données et la face d'un autre podium."""
        self.set_donnees(source._donnees, source._chemins_drapeaux)
        self._angle = source._angle
        self._angle_cible = source._angle_cible
        if self._angle != self._angle_cible:
            self._animer()
        self.update()

    def sizeHint(self):
        return QSize(TAILLE_MAX, TAILLE_MAX * HAUTEUR // LARGEUR)

    # -- Animation et souris ----------------------------------------------

    def _animer(self):
        # Repart de l'angle affiché : aucun saut si l'on reclique en route.
        self._animation.stop()
        self._animation.setStartValue(self._angle)
        self._animation.setEndValue(self._angle_cible)
        self._animation.start()

    def _actualiser_angle(self, valeur):
        self._angle = float(valeur)
        self.update()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._timer_clic.start()
            event.accept()
        else:
            super().mousePressEvent(event)

    def mouseDoubleClickEvent(self, event):
        if event.button() != Qt.MouseButton.LeftButton:
            super().mouseDoubleClickEvent(event)
            return
        self._timer_clic.stop()
        if not self._fenetre_agrandie:
            FenetrePodium(self).exec()
        event.accept()

    # -- Peinture ----------------------------------------------------------

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHints(
            QPainter.RenderHint.Antialiasing
            | QPainter.RenderHint.TextAntialiasing
            | QPainter.RenderHint.SmoothPixmapTransform
        )

        echelle = min(self.width() / LARGEUR, self.height() / HAUTEUR)
        ecrasement = max(0.005, abs(cos(radians(self._angle))))  # effet de rotation
        painter.translate(self.width() / 2, self.height() / 2)
        painter.scale(echelle * ecrasement, echelle)
        painter.translate(-LARGEUR / 2, -HAUTEUR / 2)

        # Le cadre remplit tout le widget ; le contenu reste centré.
        l, h = self.width() / echelle, self.height() / echelle
        self._dessiner_fond(painter, QRectF((LARGEUR - l) / 2, (HAUTEUR - h) / 2, l, h))
        if not self._donnees:
            painter.setPen(BLEU)
            self._texte(
                painter, QRectF(40, 150, 400, 50), "Aucun classement à afficher", 18
            )
        elif self._angle < 90:
            self._dessiner_recto(painter)
        else:
            self._dessiner_verso(painter)

    def _dessiner_fond(self, painter, rect):
        degrade = QLinearGradient(rect.topLeft(), rect.bottomLeft())
        degrade.setColorAt(0, FOND_HAUT)
        degrade.setColorAt(1, FOND_BAS)
        painter.setPen(QPen(OR, 1.6))
        painter.setBrush(degrade)
        painter.drawPath(boiserie(rect.adjusted(3, 3, -3, -3), 16))
        painter.setPen(QPen(OR, 0.7))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(boiserie(rect.adjusted(9, 9, -9, -9), 13))

        # La même dorure, retournée en miroir dans les quatre angles.
        for x, sx in ((rect.left(), 1), (rect.right(), -1)):
            for y, sy in ((rect.top(), 1), (rect.bottom(), -1)):
                painter.save()
                painter.translate(x, y)
                painter.scale(sx, sy)
                self._dessiner_dorure(painter)
                painter.restore()

    def _dessiner_dorure(self, painter):
        """Volutes et palmette, dessinées pour l'angle haut gauche."""
        volute = QPainterPath(QPointF(17, 17))
        volute.cubicTo(27, 11, 38, 11, 48, 16)
        volute.cubicTo(55, 20, 51, 28, 45, 24)
        volute.moveTo(17, 17)
        volute.cubicTo(11, 27, 11, 38, 16, 48)
        volute.cubicTo(20, 55, 28, 51, 24, 45)

        painter.setPen(QPen(OR, 1.8, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(volute)

        # Palmette en éventail dirigée vers le centre.
        painter.setPen(QPen(OR_SOMBRE, 0.6))
        painter.setBrush(OR_CLAIR)
        for angle, longueur in ((10, 13), (45, 19), (80, 13)):
            painter.save()
            painter.translate(17, 17)
            painter.rotate(angle)
            painter.drawEllipse(QRectF(2, -2.6, longueur, 5.2))
            painter.restore()
        painter.setBrush(OR)
        painter.drawEllipse(QPointF(17, 17), 3.6, 3.6)

    def _dessiner_recto(self, painter):
        painter.setPen(BLEU)
        self._texte(
            painter, QRectF(30, 20, 420, 28), "Les pays les plus visités", 22, True
        )
        painter.setPen(QPen(OR, 1.2))
        painter.drawLine(QPointF(150, 54), QPointF(330, 54))

        self._dessiner_soleil(painter, QPointF(CENTRES_X[1], 83))

        for rang, pays in enumerate(self._donnees, start=1):
            x = CENTRES_X[COLONNE[rang]]
            haut = BASE_Y - HAUTEURS[rang]
            clair, ombre = MARBRES[rang]

            # Socle de marbre avec corniche et plinthe dorées.
            marbre = QLinearGradient(x - 54, haut, x + 54, BASE_Y)
            marbre.setColorAt(0, clair)
            marbre.setColorAt(1, ombre)
            painter.setPen(QPen(OR_SOMBRE, 1))
            painter.setBrush(marbre)
            painter.drawRect(QRectF(x - 54, haut, 108, HAUTEURS[rang]))
            painter.setBrush(OR)
            painter.drawRect(QRectF(x - 60, haut - 3, 120, 8))
            painter.drawRect(QRectF(x - 60, BASE_Y - 6, 120, 8))

            painter.setPen(ENCRE)
            self._texte(
                painter, QRectF(x - 50, haut + 12, 100, 36), CHIFFRES[rang], 30, True
            )
            label = pays.get("pct_superficie_pays_label") or (
                f"{self._pourcentage(pays):g} %".replace(".", ",")
            )
            self._texte(painter, QRectF(x - 52, haut + 50, 104, 34), label, 27, True)

            painter.setPen(BLEU)
            nom = str(pays.get("nom_pays", ""))
            self._nom(painter, QRectF(x - 68, haut - 65, 136, 56), nom)

    def _dessiner_soleil(self, painter, centre):
        """Soleil du Roi-Soleil au-dessus du premier."""
        painter.save()
        painter.translate(centre)
        painter.setPen(QPen(OR, 1.2))
        for i in range(24):
            painter.drawLine(QPointF(0, -13), QPointF(0, -24 if i % 2 == 0 else -19))
            painter.rotate(15)
        painter.setPen(QPen(OR_SOMBRE, 1))
        painter.setBrush(OR)
        painter.drawEllipse(QPointF(0, 0), 11, 11)
        painter.setBrush(OR_CLAIR)
        painter.drawEllipse(QPointF(0, 0), 6, 6)
        painter.restore()

    def _dessiner_verso(self, painter):
        # Trois tableaux de même taille ; celui du 1er est surélevé.
        for rang, tableau in self._tableaux_verso:
            x = (88, 240, 392)[COLONNE[rang]]
            y = 62 if rang == 1 else 86
            painter.save()
            tableau.dessiner_dans(
                painter, QRectF(x - 72, y, 144, 204), afficher_rang=True
            )
            painter.restore()

    # -- Utilitaires -------------------------------------------------------

    @staticmethod
    def _texte(painter, rect, texte, taille, gras=False):
        """Texte centré, réduit puis abrégé s'il dépasse de sa zone."""
        police = QFont()
        police.setFamilies(["Cormorant Garamond", "Palatino Linotype", "Georgia"])
        police.setBold(gras)
        police.setPixelSize(taille)
        while (
            taille > 10
            and QFontMetricsF(police).horizontalAdvance(texte) > rect.width()
        ):
            taille -= 1
            police.setPixelSize(taille)
        texte = QFontMetricsF(police).elidedText(
            texte, Qt.TextElideMode.ElideRight, rect.width()
        )
        painter.setFont(police)
        painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, texte)

    @staticmethod
    def _nom(painter, rect, nom):
        """Nom sur une ou plusieurs lignes, posé juste au-dessus du socle."""
        police = QFont()
        police.setFamilies(["Cormorant Garamond", "Palatino Linotype", "Georgia"])
        police.setBold(True)
        options = (
            Qt.AlignmentFlag.AlignHCenter.value
            | Qt.AlignmentFlag.AlignBottom.value
            | Qt.TextFlag.TextWordWrap.value
        )
        for taille in range(24, 8, -1):
            police.setPixelSize(taille)
            occupe = QFontMetricsF(police).boundingRect(rect, options, nom)
            if occupe.width() <= rect.width() and occupe.height() <= rect.height():
                break
        painter.setFont(police)
        painter.drawText(rect, options, nom)

    @staticmethod
    def _pourcentage(pays):
        try:
            return float(pays.get("pct_superficie_pays", 0) or 0)
        except (TypeError, ValueError):
            return 0.0


# 2 -- Fenêtre d'agrandissement -----------------------------------------------


class FenetrePodium(QDialog):
    """Fenêtre affichant le podium en grand format."""

    def __init__(self, podium_source):
        super().__init__(podium_source.window())
        self.setWindowTitle("Podium des pays les plus visités")
        self.setMinimumSize(720, 500)
        self.resize(1050, 730)

        self.podium = Podium()
        self.podium._fenetre_agrandie = True
        self.podium.setMaximumSize(16777215, 16777215)
        self.podium.copier_etat(podium_source)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.addWidget(self.podium)
