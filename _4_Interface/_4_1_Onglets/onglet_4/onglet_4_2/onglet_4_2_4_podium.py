################################################################################
# Projet de cartes de voyage
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_2
# Onglet 4.2.4 – Podium des trois pays les plus visités
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from math import ceil, cos, radians

from PyQt6.QtWidgets import QWidget, QDialog, QVBoxLayout, QApplication, QSizePolicy
from PyQt6.QtCore import (
    Qt,
    QRectF,
    QPointF,
    QSize,
    QTimer,
    QVariantAnimation,
    QEasingCurve,
    QAbstractAnimation,
)
from PyQt6.QtGui import (
    QPainter,
    QColor,
    QFont,
    QFontMetricsF,
    QPen,
    QLinearGradient,
    QPainterPath,
    QPixmap,
)

from _4_Interface._4_1_Onglets.onglet_4.onglet_4_2.onglet_4_2_3_top_pays_dessin import (
    TableauPays,
)

# Tout est dessiné sur une toile fixe, puis mis à l'échelle d'un seul bloc :
# les alignements restent identiques quelle que soit la taille du widget.
LARGEUR, HAUTEUR = 480, 350
LARGEUR_TABLEAU = 144.0
HAUTEUR_TABLEAU = 204.0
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


def losange(painter, x, y, rx, ry):
    p = QPainterPath(QPointF(x - rx, y))
    p.lineTo(x, y - ry)
    p.lineTo(x + rx, y)
    p.lineTo(x, y + ry)
    p.closeSubpath()
    painter.drawPath(p)


def dessiner_separateur(painter, y=54):
    """Filet sous le titre : losange central et deux perles."""
    painter.save()
    painter.setPen(QPen(OR, 1.2))
    for s in (-1, 1):
        painter.drawLine(QPointF(240 + s * 10, y), QPointF(240 + s * 90, y))
    painter.setPen(QPen(OR_SOMBRE, 0.7))
    painter.setBrush(OR_CLAIR)
    losange(painter, 240, y, 6, 4)
    for x in (147, 333):
        painter.drawEllipse(QPointF(x, y), 2, 2)
    painter.restore()


def dessiner_frise(painter, y=328):
    """Ornement de pied : deux rinceaux symétriques."""
    painter.save()
    painter.setPen(QPen(OR, 1.3, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    for s in (-1, 1):
        r = QPainterPath(QPointF(240 + s * 9, y))
        r.cubicTo(240 + s * 22, y - 9, 240 + s * 38, y - 7, 240 + s * 44, y)
        r.cubicTo(240 + s * 48, y + 6, 240 + s * 38, y + 8, 240 + s * 37, y + 2)
        painter.drawPath(r)
        painter.drawLine(QPointF(240 + s * 44, y), QPointF(240 + s * 78, y))
    painter.setBrush(OR_CLAIR)
    losange(painter, 240, y, 5, 7)
    painter.restore()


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
        self._drapeaux_dict = {}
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

    def set_donnees(self, donnees, drapeaux_dict=None):
        """donnees : dictionnaires avec nom_pays et pct_superficie_pays."""

        self._donnees = sorted(donnees or [], key=self._pourcentage, reverse=True)[:3]

        # Ne conserver que les drapeaux des trois pays affichés.
        drapeaux_dict = drapeaux_dict or {}
        noms_pays = {str(pays.get("pays", "")) for pays in self._donnees}

        self._drapeaux_dict = {
            nom: chemin for nom, chemin in drapeaux_dict.items() if nom in noms_pays
        }

        tableaux = {}

        for rang, pays in enumerate(self._donnees, start=1):
            nom = str(pays.get("pays", ""))
            drapeau_temp = self._drapeaux_dict.get(nom, None)
            tableaux[rang] = TableauPays(pays, rang=rang, drapeau=drapeau_temp)

        self._tableaux_verso = [(r, tableaux[r]) for r in (2, 1, 3) if r in tableaux]
        self.update()

    def retourner(self):
        self._angle_cible = 0.0 if self._angle_cible else 180.0
        self._animer()

    def copier_etat(self, source):
        """Reprend les données et la face d'un autre podium."""
        self.set_donnees(source._donnees, source._drapeaux_dict)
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
            fenetre = FenetrePodium(self)
            fenetre.exec()
            fenetre.deleteLater()  # évite d'accumuler les fenêtres fermées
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

        dessiner_frise(painter)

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
        dessiner_separateur(painter)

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


# 3 -- Galerie des pays entièrement visités -----------------------------------


class GaleriePaysTermines(QWidget):
    """Galerie animée des pays entièrement visités.

    Affiche trois illustrations simultanément sur une seule rangée.
    Lorsque plus de trois pays sont présents, le bandeau avance
    automatiquement d'une illustration toutes les 12 secondes.

    Les illustrations sont dessinées par TableauPays, sans rang.
    """

    # Dimensions identiques au podium
    LARGEUR = LARGEUR
    HAUTEUR = HAUTEUR

    # Disposition des illustrations
    NB_VISIBLES = 3
    LARGEUR_CARTE = 144
    HAUTEUR_CARTE = 204
    ESPACEMENT = 8

    # Défilement
    INTERVALLE_DEFILEMENT = 12_000  # 12 secondes
    DUREE_TRANSITION = 600  # 0,6 seconde

    PAS = LARGEUR_CARTE + ESPACEMENT

    def __init__(self, parent=None):
        super().__init__(parent)

        # === Dimensions et apparence générale === #
        self.setMinimumSize(260, 190)
        self.setMaximumSize(
            TAILLE_MAX,
            TAILLE_MAX * HAUTEUR // LARGEUR,
        )
        self.setSizePolicy(
            QSizePolicy.Policy.Preferred,
            QSizePolicy.Policy.Preferred,
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        # === Données === #
        self._donnees = []
        self._tableaux = []
        self._images = {}
        self._survol = False

        # Index du premier pays affiché
        self._index_depart = 0

        # Décalage horizontal pendant l'animation
        self._decalage = 0.0

        # === Animation du défilement === #
        self._animation = QVariantAnimation(self)
        self._animation.setDuration(self.DUREE_TRANSITION)
        self._animation.setEasingCurve(QEasingCurve.Type.InOutCubic)

        self._animation.valueChanged.connect(self._actualiser_decalage)
        self._animation.finished.connect(self._terminer_transition)

        # === Timer de défilement === #
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.setInterval(self.INTERVALLE_DEFILEMENT)
        self._timer.timeout.connect(self._demarrer_transition)

        # Zoom
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    # -- API publique -----------------------------------------------------

    def set_donnees(self, donnees, drapeaux_dict: dict | None = None):
        """Prépare les illustrations des pays à afficher.

        donnees : liste de dictionnaires contenant notamment
                  nom_pays et pct_superficie_pays.

        drapeau : dictionnaire facultatif associant un pays
                           à son drapeau.
        """

        # Arrêt et remise à zéro d'une éventuelle animation précédente
        self._timer.stop()
        self._animation.stop()

        self._donnees = [dict(pays or {}) for pays in (donnees or [])]

        self._tableaux = []
        self._images.clear()
        self._index_depart = 0
        self._decalage = 0.0

        drapeaux_dict = drapeaux_dict or {}

        # Création des tableaux une seule fois, jamais pendant la peinture
        for pays in self._donnees:

            nom = str(pays.get("pays") or "")
            drapeau_temp = drapeaux_dict.get(nom) or pays.get("drapeau")

            tableau = TableauPays(
                pays,
                rang=None,
                drapeau=drapeau_temp,
            )

            self._tableaux.append(tableau)

        # Activation du défilement uniquement si nécessaire
        self._relancer()

        self.update()

    def sizeHint(self):
        """Même taille préférentielle que le podium."""
        return QSize(
            TAILLE_MAX,
            TAILLE_MAX * HAUTEUR // LARGEUR,
        )

    # -- Animation --------------------------------------------------------

    def _demarrer_transition(self):
        """Fait glisser les illustrations d'une position vers la gauche."""

        if len(self._tableaux) <= self.NB_VISIBLES:
            return

        self._animation.stop()

        self._animation.setStartValue(0.0)
        self._animation.setEndValue(-float(self.PAS))

        self._animation.start()

    def _actualiser_decalage(self, valeur):
        """Actualise la position horizontale pendant le défilement."""

        self._decalage = float(valeur)
        self.update()

    def _terminer_transition(self):
        """Valide le déplacement et prépare le prochain défilement."""

        if len(self._tableaux) <= self.NB_VISIBLES:
            return

        # Le premier pays devient le suivant
        self._index_depart = (self._index_depart + 1) % len(self._tableaux)

        # Réinitialisation du décalage : aucune rupture visuelle,
        # car l'illustration suivante occupe déjà la bonne position.
        self._decalage = 0.0

        self.update()

        # Attente avant le prochain déplacement
        self._relancer()

    # -- Peinture ---------------------------------------------------------

    def _zone_galerie(self):
        """Zone exacte occupée par les trois tableaux visibles."""

        largeur = (
            self.NB_VISIBLES * self.LARGEUR_CARTE
            + (self.NB_VISIBLES - 1) * self.ESPACEMENT
        )

        return QRectF(16, 70, largeur, 225)

    def paintEvent(self, event):

        painter = QPainter(self)

        painter.setRenderHints(
            QPainter.RenderHint.Antialiasing
            | QPainter.RenderHint.TextAntialiasing
            | QPainter.RenderHint.SmoothPixmapTransform
        )

        # Mise à l'échelle de la toile, comme pour le podium
        echelle = min(
            self.width() / self.LARGEUR,
            self.height() / self.HAUTEUR,
        )

        if echelle <= 0:
            return

        painter.translate(
            self.width() / 2,
            self.height() / 2,
        )
        painter.scale(echelle, echelle)
        painter.translate(
            -self.LARGEUR / 2,
            -self.HAUTEUR / 2,
        )

        # Dimensions du fond après mise à l'échelle
        largeur = self.width() / echelle
        hauteur = self.height() / echelle

        rect_fond = QRectF(
            (self.LARGEUR - largeur) / 2,
            (self.HAUTEUR - hauteur) / 2,
            largeur,
            hauteur,
        )

        self._dessiner_fond(painter, rect_fond)

        # Titre
        painter.setPen(BLEU)

        Podium._texte(
            painter,
            QRectF(30, 20, 420, 28),
            "Pays entièrement visités",
            22,
            True,
        )

        # Séparation décorative
        dessiner_separateur(painter)

        # Message éventuel en l'absence de données
        if not self._tableaux:

            painter.setPen(BLEU)

            Podium._texte(
                painter,
                QRectF(30, 145, 420, 45),
                "Aucun pays entièrement visité",
                17,
            )

            return

            # === Dessin des tableaux === #

        painter.save()

        # Découpage uniquement lorsque le défilement est actif
        if len(self._tableaux) > self.NB_VISIBLES:
            painter.setClipRect(self._zone_galerie())

        for index, x in self._positions_tableaux():

            self._dessiner_tableau(
                painter,
                self._tableaux[index],
                x,
            )

        painter.restore()

    def _dessiner_tableau(self, painter, tableau, x):
        """Colle l'image du tableau : rien ne peut sortir de la découpe."""
        rect = QRectF(x, 82, self.LARGEUR_CARTE, self.HAUTEUR_CARTE)
        image = self._image_tableau(tableau)
        painter.drawPixmap(rect, image, QRectF(image.rect()))

    def _image_tableau(self, tableau):
        echelle = min(self.width() / self.LARGEUR, self.height() / self.HAUTEUR)
        echelle *= self.devicePixelRatioF()  # net sur les écrans haute densité
        taille = QSize(
            ceil(self.LARGEUR_CARTE * echelle), ceil(self.HAUTEUR_CARTE * echelle)
        )
        image = self._images.get(id(tableau))
        if image is None or image.size() != taille:
            image = QPixmap(taille)
            image.fill(Qt.GlobalColor.transparent)
            p = QPainter(image)
            p.setRenderHints(
                QPainter.RenderHint.Antialiasing
                | QPainter.RenderHint.TextAntialiasing
                | QPainter.RenderHint.SmoothPixmapTransform
            )
            p.scale(
                taille.width() / self.LARGEUR_CARTE,
                taille.height() / self.HAUTEUR_CARTE,
            )
            carte = QRectF(0, 0, self.LARGEUR_CARTE, self.HAUTEUR_CARTE)
            tableau.dessiner_dans(p, carte, afficher_rang=False)
            p.end()
            self._images[id(tableau)] = image
        return image

    # -- Pause du défilement (survol, onglet caché, fenêtre ouverte) ------

    def _relancer(self):
        if (
            len(self._tableaux) > self.NB_VISIBLES
            and self.isVisible()
            and not self._survol
            and QApplication.activeModalWidget() is None
            and self._animation.state() != QAbstractAnimation.State.Running
        ):
            self._timer.start()

    def enterEvent(self, event):
        self._survol = True
        self._timer.stop()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._survol = False
        self._relancer()
        super().leaveEvent(event)

    def showEvent(self, event):
        super().showEvent(event)
        self._relancer()

    def hideEvent(self, event):
        self._timer.stop()
        super().hideEvent(event)

    def _ouvrir_tableau(self, tableau):
        self._timer.stop()
        fenetre = FenetreTableauPays(tableau=tableau, parent=self)
        fenetre.exec()
        fenetre.deleteLater()
        self._survol = self.underMouse()
        self._relancer()

    # -- Décor -----------------------------------------------------------------

    def _dessiner_fond(self, painter, rect):
        """Réutilise exactement le fond décoratif du podium."""

        Podium._dessiner_fond(self, painter, rect)

    def _dessiner_dorure(self, painter):
        """Permet à la méthode du podium de dessiner ses quatre angles."""

        Podium._dessiner_dorure(self, painter)

        # -- Interaction souris ------------------------------------------------

    def _positions_tableaux(self):
        """Renvoie les indices et positions actuelles des tableaux visibles."""

        n = len(self._tableaux)

        if n == 0:
            return []

        # Trois tableaux ou moins : disposition centrée
        if n <= self.NB_VISIBLES:

            largeur_totale = n * self.LARGEUR_CARTE + (n - 1) * self.ESPACEMENT

            x_depart = (self.LARGEUR - largeur_totale) / 2

            return [(i, x_depart + i * self.PAS) for i in range(n)]

        # Galerie défilante : quatre positions, dont une hors champ
        return [
            (
                (self._index_depart + position) % n,
                16 + position * self.PAS + self._decalage,
            )
            for position in range(self.NB_VISIBLES + 1)
        ]

    # -- Zoom ------------------------------------------------------------------

    def _position_logique(self, position):
        """Convertit une position souris réelle en coordonnées du dessin."""

        echelle = min(
            self.width() / self.LARGEUR,
            self.height() / self.HAUTEUR,
        )

        if echelle <= 0:
            return None

        return QPointF(
            (position.x() - self.width() / 2) / echelle + self.LARGEUR / 2,
            (position.y() - self.height() / 2) / echelle + self.HAUTEUR / 2,
        )

    def mousePressEvent(self, event):
        """Ouvre le tableau correspondant au clic."""

        if event.button() != Qt.MouseButton.LeftButton:
            super().mousePressEvent(event)
            return

        position = self._position_logique(event.position())

        if position is None:
            return

        # Respect de la zone de découpage utilisée pendant la peinture
        if len(self._tableaux) > self.NB_VISIBLES:

            zone = self._zone_galerie()

            if not zone.contains(position):
                return

        # Recherche du tableau situé sous la souris
        for index, x in self._positions_tableaux():

            rect = QRectF(
                x,
                82,
                self.LARGEUR_CARTE,
                self.HAUTEUR_CARTE,
            )

            if rect.contains(position):
                event.accept()
                self._ouvrir_tableau(self._tableaux[index])
                return

        super().mousePressEvent(event)


# 4 -- Fenêtre d'agrandissement d'un tableau -------------------------------


class ApercuTableauPays(QWidget):
    """Affiche un TableauPays agrandi, sans modifier son dessin."""

    def __init__(self, tableau, parent=None):
        super().__init__(parent)

        self.tableau = tableau

        self.setMinimumSize(300, 425)
        self.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )

    def sizeHint(self):
        return QSize(432, 612)

    def paintEvent(self, event):

        painter = QPainter(self)

        painter.setRenderHints(
            QPainter.RenderHint.Antialiasing
            | QPainter.RenderHint.TextAntialiasing
            | QPainter.RenderHint.SmoothPixmapTransform
        )

        marge = 14

        largeur_disponible = self.width() - 2 * marge
        hauteur_disponible = self.height() - 2 * marge

        # Respect des proportions originales du tableau (144 x 204)
        echelle = min(
            largeur_disponible / LARGEUR_TABLEAU,
            hauteur_disponible / HAUTEUR_TABLEAU,
        )

        largeur = LARGEUR_TABLEAU * echelle
        hauteur = HAUTEUR_TABLEAU * echelle

        rect = QRectF(
            (self.width() - largeur) / 2,
            (self.height() - hauteur) / 2,
            largeur,
            hauteur,
        )

        self.tableau.dessiner_dans(
            painter,
            rect,
            afficher_rang=False,
        )


class FenetreTableauPays(QDialog):
    """Fenêtre affichant une illustration de pays en grand format."""

    def __init__(self, tableau, parent=None):
        super().__init__(parent.window() if parent else None)

        self.setWindowTitle(tableau.nom)
        self.setMinimumSize(380, 540)
        self.resize(500, 700)

        self.setSizeGripEnabled(True)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)

        self.apercu = ApercuTableauPays(tableau)
        layout.addWidget(self.apercu)
