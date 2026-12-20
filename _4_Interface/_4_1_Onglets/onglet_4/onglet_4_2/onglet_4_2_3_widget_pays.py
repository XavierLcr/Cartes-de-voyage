################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_2                                #
# Onglet 4.2.3 – Partie classement des pays visités                            #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import (
    Qt,
    QRectF,
    QPointF,
    QVariantAnimation,
    QEasingCurve,
    QTimer,
)
from PyQt6.QtWidgets import (
    QWidget,
    QSizePolicy,
    QDialog,
    QVBoxLayout,
    QApplication,
)
from PyQt6.QtGui import (
    QPainter,
    QColor,
    QFont,
    QLinearGradient,
    QPainterPath,
    QPen,
)

from _0_Utilitaires._0_3_fonctions_utiles_pyqt6 import (
    _trouver_police_disponible,
    _QColor_avec_alpha,
    ombre_onglet_4_6,
)

# 1 -- Fenêtre d'affichage agrandi de l'illustration ---------------------------


class FenetreIllustrationPays(QDialog):
    """
    Fenêtre indépendante permettant d'admirer l'illustration d'un pays.

    - Fenêtre maximisée à l'ouverture.
    - Conservation des proportions de l'illustration.
    - Fond ivoire et cadre champagne.
    - Fermeture avec Échap ou le bouton de fermeture.
    """

    def __init__(
        self,
        nom_pays: str,
        fonction_icone,
        parent=None,
    ):

        super().__init__(parent)

        self.nom_pays = nom_pays
        self.fonction_icone = fonction_icone

        self.setWindowTitle(f"Illustration — {nom_pays}")
        self.setWindowFlags(
            Qt.WindowType.Window
            | Qt.WindowType.WindowCloseButtonHint
            | Qt.WindowType.WindowMinMaxButtonsHint
        )

        self.setMinimumSize(500, 500)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)

        self.setStyleSheet("""
            QDialog {
                background-color: #F3F0E8;
            }
        """)

        # Conteneur principal
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(0)

        self.illustration = QWidgetIllustration(
            nom_pays=self.nom_pays,
            fonction_icone=self.fonction_icone,
            parent=self,
        )

        layout.addWidget(self.illustration)


# 1.1 -- Widget de dessin de la grande illustration ----------------------------


class QWidgetIllustration(QWidget):
    """Dessine l'illustration agrandie dans un cadre carré."""

    def __init__(self, nom_pays, fonction_icone, parent=None):

        super().__init__(parent)

        self.nom_pays = nom_pays
        self.fonction_icone = fonction_icone

        self.police_principale = _trouver_police_disponible(
            [
                "Cormorant Garamond",
                "CormorantGaramond",
                "Georgia",
                "Palatino Linotype",
                "Baskerville",
                "Segoe UI",
            ]
        )

        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

    def paintEvent(self, event):

        painter = QPainter(self)

        try:
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)
            painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)

            w = self.width()
            h = self.height()

            # Fond général
            painter.fillRect(self.rect(), QColor("#F3F0E8"))

            # Dimensions disponibles
            marge = min(w, h) * 0.045
            hauteur_nom = min(h * 0.12, 100)

            taille = min(
                w - 2 * marge,
                h - 2 * marge - hauteur_nom,
            )

            # Illustration carrée
            rect_cadre = QRectF(
                (w - taille) / 2,
                (h - hauteur_nom - taille) / 2,
                taille,
                taille,
            )

            epaisseur = taille * 0.045

            # Cadre champagne
            degrade = QLinearGradient(
                rect_cadre.topLeft(),
                rect_cadre.bottomRight(),
            )
            degrade.setColorAt(0.0, QColor("#D8CBAF"))
            degrade.setColorAt(0.5, QColor("#BBAA8B"))
            degrade.setColorAt(1.0, QColor("#D1C1A3"))

            painter.setPen(QPen(QColor("#A99879"), max(1.0, taille * 0.004)))
            painter.setBrush(degrade)
            painter.drawRoundedRect(
                rect_cadre,
                taille * 0.025,
                taille * 0.025,
            )

            # Toile intérieure
            rect_toile = rect_cadre.adjusted(
                epaisseur,
                epaisseur,
                -epaisseur,
                -epaisseur,
            )

            chemin_toile = QPainterPath()
            chemin_toile.addRoundedRect(
                rect_toile,
                taille * 0.008,
                taille * 0.008,
            )

            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor("#F4F2EC"))
            painter.drawPath(chemin_toile)

            # Dessin de l'icône
            if self.fonction_icone is not None:

                painter.save()

                try:
                    painter.setClipPath(chemin_toile)

                    self.fonction_icone(
                        painter,
                        rect_toile.center(),
                        min(rect_toile.width(), rect_toile.height()) * 0.98,
                    )

                finally:
                    painter.restore()

            # Nom du pays
            rect_nom = QRectF(
                marge,
                rect_cadre.bottom() + hauteur_nom * 0.12,
                w - 2 * marge,
                hauteur_nom * 0.75,
            )

            taille_police = max(12, int(min(w, h) * 0.035))

            police = QFont(
                self.police_principale,
                taille_police,
                QFont.Weight.DemiBold,
            )

            painter.setFont(police)
            painter.setPen(QColor("#454640"))

            while (
                painter.fontMetrics().horizontalAdvance(self.nom_pays)
                > rect_nom.width()
                and taille_police > 8
            ):
                taille_police -= 1
                police.setPointSize(taille_police)
                painter.setFont(police)

            painter.drawText(
                rect_nom,
                Qt.AlignmentFlag.AlignCenter,
                self.nom_pays,
            )

        finally:
            painter.end()


# 2 -- Widget de création de la bulle associée à un pays donné -----------------


class CarteClassementPays(QWidget):
    """
    Carte compacte pour une ligne du classement des pays visités.

    Face avant :
    - badge de classement
    - nom du pays
    - pourcentage de superficie visitée
    - mini barre de progression

    Face arrière :
    - illustration du pays
    - nom du pays

    Fonctionnement :
    - survol : retournement vers l'illustration
    - clic : verrouillage de l'illustration
    - après un délai paramétrable : retour automatique au classement
    """

    def __init__(
        self,
        classement: str,
        nom_pays: str,
        pct_label: str,
        parent=None,
        fonction_icone=None,
        autoriser_rotation: bool = True,
        duree_affichage_icone: float | None = 5.0,
    ) -> None:

        super().__init__(parent)

        self.classement = classement
        self.nom_pays = nom_pays
        self.pct_label = pct_label

        # Fonction de dessin de l'icône du pays
        self.fonction_icone = fonction_icone

        # Paramètres de retournement
        self.autoriser_rotation = bool(
            autoriser_rotation and fonction_icone is not None
        )
        self.duree_affichage_icone = duree_affichage_icone

        self._angle_rotation = 0.0
        self._retour_verrouille = False

        # Valeur numérique du pourcentage
        self._pct_valeur = self._extraire_pourcentage(pct_label)

        # Police principale
        self.police_principale = _trouver_police_disponible(
            [
                "Cormorant Garamond",
                "CormorantGaramond",
                "Georgia",
                "Palatino Linotype",
                "Baskerville",
                "Segoe UI",
            ]
        )

        # Dimensions et apparence générale
        self.setMinimumSize(80, 95)
        self.setSizePolicy(
            QSizePolicy.Policy.Preferred,
            QSizePolicy.Policy.Preferred,
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        # Curseur interactif uniquement si une icône est disponible
        if self.autoriser_rotation:
            self.setCursor(Qt.CursorShape.PointingHandCursor)

        # Animation du retournement
        self._animation_rotation = QVariantAnimation(self)
        self._animation_rotation.setDuration(400)
        self._animation_rotation.setStartValue(0.0)
        self._animation_rotation.setEndValue(180.0)
        self._animation_rotation.setEasingCurve(QEasingCurve.Type.InOutCubic)
        self._animation_rotation.valueChanged.connect(self._actualiser_angle)

        # Ombre de la carte
        self.setGraphicsEffect(ombre_onglet_4_6(style=1, parent=self))

        # Minuteur de retour automatique
        self._minuteur_retour = QTimer(self)
        self._minuteur_retour.setSingleShot(True)
        self._minuteur_retour.timeout.connect(self._retourner_face_avant)

        # Gestion différée du simple clic pour détecter les doubles clics
        self._minuteur_clic = QTimer(self)
        self._minuteur_clic.setSingleShot(True)
        self._minuteur_clic.setInterval(
            QApplication.instance().styleHints().mouseDoubleClickInterval()
        )
        self._minuteur_clic.timeout.connect(self._traiter_clic_simple)

        # Référence à la fenêtre d'agrandissement
        self._fenetre_illustration = None

    # 1.1 -- Extraction du pourcentage -----------------------------------------

    @staticmethod
    def _extraire_pourcentage(pct_label: str) -> float:
        """Extrait la valeur numérique d'un label du type '42 %' ou '3.5%'."""

        chiffres = ""

        for c in pct_label:
            if c.isdigit() or c == ".":
                chiffres += c
            elif chiffres:
                break

        try:
            return max(0.0, min(100.0, float(chiffres)))
        except ValueError:
            return 0.0

    # 1.2 -- Gestion de l'animation --------------------------------------------

    def _actualiser_angle(self, valeur):
        """Actualise l'angle de retournement."""

        if valeur is None:
            return

        self._angle_rotation = float(valeur)
        self.update()

    def _animer_rotation(self, angle_cible: float):
        """Lance l'animation vers l'angle demandé."""

        self._animation_rotation.stop()

        self._animation_rotation.setStartValue(self._angle_rotation)
        self._animation_rotation.setEndValue(float(angle_cible))

        self._animation_rotation.start()

    def _retourner_face_avant(self):
        """Déverrouille l'illustration et revient au classement."""

        self._retour_verrouille = False
        self._animer_rotation(0)

    def _demarrer_minuteur_retour(self):
        """Programme le retour automatique à la face avant."""

        self._minuteur_retour.stop()

        if self.duree_affichage_icone is not None:
            duree_ms = max(
                0,
                int(self.duree_affichage_icone * 1000),
            )

            self._minuteur_retour.start(duree_ms)

    # 1.3 -- Gestion des événements souris -------------------------------------

    def enterEvent(self, event):
        """Retourne la carte au survol."""

        if self.autoriser_rotation and not self._retour_verrouille:
            self._animer_rotation(180)

        super().enterEvent(event)

    def leaveEvent(self, event):
        """Revient au classement lorsque la souris quitte la carte."""

        if self.autoriser_rotation and not self._retour_verrouille:
            self._animer_rotation(0)

        super().leaveEvent(event)

    def mousePressEvent(self, event):
        """Diffère le simple clic pour permettre la détection du double-clic."""

        if self.autoriser_rotation and event.button() == Qt.MouseButton.LeftButton:

            self._minuteur_clic.start()
            event.accept()
            return

        super().mousePressEvent(event)

    def mouseDoubleClickEvent(self, event):
        """Ouvre l'illustration en grand au double-clic."""

        if self.autoriser_rotation and event.button() == Qt.MouseButton.LeftButton:

            # Annulation du simple clic précédemment détecté
            self._minuteur_clic.stop()

            # Arrêt du retour automatique
            self._minuteur_retour.stop()

            # Ouverture de la fenêtre
            self._ouvrir_illustration_agrandie()

            event.accept()
            return

        super().mouseDoubleClickEvent(event)

    def _traiter_clic_simple(self):
        """Applique le comportement habituel du simple clic."""

        self._retour_verrouille = not self._retour_verrouille

        if self._retour_verrouille:
            self._animer_rotation(180)
            self._demarrer_minuteur_retour()

        else:
            self._minuteur_retour.stop()
            self._animer_rotation(0)

    def _ouvrir_illustration_agrandie(self):
        """Ouvre une fenêtre indépendante avec l'illustration agrandie."""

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
            nom_pays=self.nom_pays,
            fonction_icone=self.fonction_icone,
            parent=self.window(),
        )

        self._fenetre_illustration.finished.connect(
            lambda _: setattr(self, "_fenetre_illustration", None)
        )

        self._fenetre_illustration.show()

    # 1.4 -- Dessin général ----------------------------------------------------

    def paintEvent(self, event):

        painter = QPainter(self)

        try:
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)
            painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)

            w, h = self.width(), self.height()

            # Transformation autour du centre de la carte
            painter.translate(w / 2, h / 2)

            # Réduction progressive de la largeur pour simuler le retournement
            facteur = abs(
                __import__("math").cos(__import__("math").radians(self._angle_rotation))
            )

            painter.scale(max(0.015, facteur), 1)
            painter.translate(-w / 2, -h / 2)

            # Choix de la face visible
            if self._angle_rotation < 90:
                self._dessiner_face_avant(painter)
            else:
                self._dessiner_face_arriere(painter)

        finally:
            painter.end()

    # 1.5 -- Face avant : classement ------------------------------------------

    def _dessiner_face_avant(self, painter):
        """Dessine la face classement dans un style de carte de collection."""

        w, h = self.width(), self.height()
        cote = min(w, h)

        painter.save()
        try:
            rect_carte = QRectF(2, 2, w - 4, h - 4)
            rayon = min(12, cote * 0.105)

            chemin_carte = QPainterPath()
            chemin_carte.addRoundedRect(rect_carte, rayon, rayon)

            # Papier ivoire, plutôt qu'un fond blanc brillant.
            degrade_fond = QLinearGradient(
                rect_carte.topLeft(), rect_carte.bottomRight()
            )
            degrade_fond.setColorAt(0.0, QColor("#F8F4EB"))
            degrade_fond.setColorAt(1.0, QColor("#EDE4D4"))

            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(degrade_fond)
            painter.drawPath(chemin_carte)

            # Double filet évoquant le bord d'une ancienne carte encadrée.
            pen_exterieur = QPen(QColor("#B4A17F"))
            pen_exterieur.setWidthF(max(0.9, cote * 0.012))
            painter.setPen(pen_exterieur)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawPath(chemin_carte)

            rect_filet = rect_carte.adjusted(3.2, 3.2, -3.2, -3.2)
            pen_interieur = QPen(QColor("#D5C8AE"))
            pen_interieur.setWidthF(max(0.55, cote * 0.006))
            painter.setPen(pen_interieur)
            painter.drawRoundedRect(
                rect_filet, max(3, rayon * 0.65), max(3, rayon * 0.65)
            )

            self._dessiner_ornements_angles(
                painter,
                rect_filet.adjusted(2, 2, -2, -2),
                QColor("#C6B99F"),
                echelle=0.85,
            )

            # Médaillon du classement : bronze doux, centre ivoire.
            rayon_badge = min(w * 0.16, h * 0.14)
            centre_badge = QPointF(w / 2, h * 0.235)
            rect_badge = QRectF(
                centre_badge.x() - rayon_badge,
                centre_badge.y() - rayon_badge,
                rayon_badge * 2,
                rayon_badge * 2,
            )

            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(_QColor_avec_alpha(QColor("#4C3A26"), 35))
            painter.drawEllipse(rect_badge.translated(0, max(1.0, cote * 0.012)))

            degrade_badge = QLinearGradient(
                rect_badge.topLeft(), rect_badge.bottomRight()
            )
            degrade_badge.setColorAt(0.0, QColor("#D6C9AE"))
            degrade_badge.setColorAt(0.48, QColor("#B5A17E"))
            degrade_badge.setColorAt(1.0, QColor("#958366"))
            painter.setBrush(degrade_badge)
            painter.drawEllipse(rect_badge)

            rect_badge_interieur = rect_badge.adjusted(2.1, 2.1, -2.1, -2.1)
            painter.setBrush(QColor("#F2EADB"))
            painter.setPen(QPen(QColor("#E2D2AE"), max(0.6, cote * 0.007)))
            painter.drawEllipse(rect_badge_interieur)

            police_badge = QFont(
                self.police_principale,
                max(7, int(rayon_badge * 0.78)),
                QFont.Weight.DemiBold,
            )
            painter.setFont(police_badge)
            painter.setPen(QColor("#59452F"))
            painter.drawText(
                rect_badge_interieur,
                Qt.AlignmentFlag.AlignCenter,
                self.classement,
            )

            # Nom du pays : typographie sérif et espace généreux.
            police_nom = QFont(
                self.police_principale,
                max(8, int(cote * 0.092)),
                QFont.Weight.DemiBold,
            )
            painter.setFont(police_nom)
            painter.setPen(QColor("#343A3A"))

            rect_nom = QRectF(w * 0.075, h * 0.425, w * 0.85, h * 0.235)
            self._dessiner_texte_wrap(painter, rect_nom, self.nom_pays)

            # Petit séparateur gravé entre le nom et la statistique.
            y_separateur = h * 0.690
            largeur_separateur = w * 0.42
            pen_separateur = QPen(QColor("#C4AD82"))
            pen_separateur.setWidthF(max(0.6, cote * 0.006))
            painter.setPen(pen_separateur)
            painter.drawLine(
                QPointF(w / 2 - largeur_separateur / 2, y_separateur),
                QPointF(w / 2 + largeur_separateur / 2, y_separateur),
            )
            painter.setBrush(QColor("#B18D59"))
            painter.setPen(Qt.PenStyle.NoPen)
            r_point = max(1.0, cote * 0.014)
            painter.drawEllipse(
                QRectF(
                    w / 2 - r_point, y_separateur - r_point, r_point * 2, r_point * 2
                )
            )

            # Pourcentage visité.
            police_pct = QFont(
                self.police_principale,
                max(7, int(cote * 0.078)),
                QFont.Weight.DemiBold,
            )
            painter.setFont(police_pct)
            painter.setPen(QColor("#806746"))

            rect_pct = QRectF(w * 0.08, h * 0.725, w * 0.84, h * 0.12)
            painter.drawText(
                rect_pct,
                Qt.AlignmentFlag.AlignCenter,
                self.pct_label,
            )

            # Barre fine, proche d'un trait de gravure.
            largeur_barre = w * 0.66
            hauteur_barre = max(2.4, h * 0.024)
            x_barre = (w - largeur_barre) / 2
            y_barre = h * 0.895
            rect_barre = QRectF(x_barre, y_barre, largeur_barre, hauteur_barre)

            chemin_barre = QPainterPath()
            chemin_barre.addRoundedRect(
                rect_barre, hauteur_barre / 2, hauteur_barre / 2
            )
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor("#D8CEBC"))
            painter.drawPath(chemin_barre)

            largeur_remplie = largeur_barre * (self._pct_valeur / 100.0)
            if largeur_remplie > 0:
                rect_remplie = QRectF(x_barre, y_barre, largeur_remplie, hauteur_barre)
                chemin_rempli = QPainterPath()
                chemin_rempli.addRoundedRect(
                    rect_remplie, hauteur_barre / 2, hauteur_barre / 2
                )

                degrade_barre = QLinearGradient(
                    rect_remplie.topLeft(), rect_remplie.topRight()
                )
                degrade_barre.setColorAt(0.0, QColor("#A99A7D"))
                degrade_barre.setColorAt(1.0, QColor("#C5B697"))
                painter.setBrush(degrade_barre)
                painter.drawPath(chemin_rempli)

        finally:
            painter.restore()

    # 1.6 -- Face arrière : illustration du pays ------------------------------

    def _dessiner_face_arriere(self, painter):
        """Intègre l'illustration dans un cadre contemporain aux accents classiques."""

        w, h = self.width(), self.height()
        cote = min(w, h)

        painter.save()
        try:
            rect_carte = QRectF(2, 2, w - 4, h - 4)
            rayon_carte = min(12, cote * 0.105)

            chemin_carte = QPainterPath()
            chemin_carte.addRoundedRect(rect_carte, rayon_carte, rayon_carte)

            # Fond clair et neutre : le dessin reste l'élément principal.
            degrade_fond = QLinearGradient(
                rect_carte.topLeft(), rect_carte.bottomRight()
            )
            degrade_fond.setColorAt(0.0, QColor("#F7F5EF"))
            degrade_fond.setColorAt(1.0, QColor("#EAE6DC"))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(degrade_fond)
            painter.drawPath(chemin_carte)

            # Contour extérieur taupe, avec un filet champagne très discret.
            painter.setPen(QPen(QColor("#A99B82"), max(0.8, cote * 0.009)))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawPath(chemin_carte)

            rect_filet = rect_carte.adjusted(3.0, 3.0, -3.0, -3.0)
            painter.setPen(QPen(QColor("#D4C6A8"), max(0.5, cote * 0.005)))
            painter.drawRoundedRect(
                rect_filet, max(3, rayon_carte * 0.65), max(3, rayon_carte * 0.65)
            )

            # --- Dimensions du cadre carré ---
            taille_cadre = min(
                w * 0.87,  # Largeur disponible
                h * 0.735,  # Hauteur disponible (on réserve la place du nom)
            )

            epaisseur_cadre = taille_cadre * 0.055

            rect_cadre = QRectF(
                (w - taille_cadre) / 2,
                h * 0.055,
                taille_cadre,
                taille_cadre,
            )

            # --- Cadre champagne ---
            degrade_cadre = QLinearGradient(
                rect_cadre.topLeft(),
                rect_cadre.bottomRight(),
            )
            degrade_cadre.setColorAt(0.0, QColor("#D8CBAF"))
            degrade_cadre.setColorAt(0.5, QColor("#BBAA8B"))
            degrade_cadre.setColorAt(1.0, QColor("#D1C1A3"))

            painter.setPen(QPen(QColor("#A99879"), taille_cadre * 0.008))
            painter.setBrush(degrade_cadre)

            painter.drawRoundedRect(
                rect_cadre,
                taille_cadre * 0.045,
                taille_cadre * 0.045,
            )

            # --- Filet intérieur ---
            rect_liseret = rect_cadre.adjusted(
                epaisseur_cadre * 0.3,
                epaisseur_cadre * 0.3,
                -epaisseur_cadre * 0.3,
                -epaisseur_cadre * 0.3,
            )

            painter.setPen(QPen(QColor("#EEE7D9"), taille_cadre * 0.008))
            painter.setBrush(Qt.BrushStyle.NoBrush)

            painter.drawRoundedRect(
                rect_liseret,
                taille_cadre * 0.025,
                taille_cadre * 0.025,
            )

            # --- Surface carrée de l'illustration ---
            rect_toile = rect_cadre.adjusted(
                epaisseur_cadre,
                epaisseur_cadre,
                -epaisseur_cadre,
                -epaisseur_cadre,
            )

            chemin_toile = QPainterPath()
            chemin_toile.addRoundedRect(
                rect_toile,
                taille_cadre * 0.012,
                taille_cadre * 0.012,
            )

            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor("#F4F2EC"))
            painter.drawPath(chemin_toile)

            painter.setPen(QPen(QColor("#D2C9B9"), taille_cadre * 0.004))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawPath(chemin_toile)

            # --- Illustration ---
            if self.fonction_icone is not None:

                painter.save()
                try:
                    painter.setClipPath(chemin_toile)

                    centre_icone = rect_toile.center()

                    taille_icone = min(rect_toile.width(), rect_toile.height()) * 0.98

                    self.fonction_icone(
                        painter,
                        centre_icone,
                        taille_icone,
                    )

                finally:
                    painter.restore()

            # Cartouche sobre, presque contemporain : il identifie le pays
            # sans concurrencer l'illustration.
            rect_plaque = QRectF(w * 0.105, h * 0.815, w * 0.79, h * 0.115)
            painter.setPen(QPen(QColor("#C7B99E"), max(0.55, cote * 0.005)))
            painter.setBrush(QColor("#F2EFE7"))
            painter.drawRoundedRect(
                rect_plaque, max(2, cote * 0.018), max(2, cote * 0.018)
            )

            taille_police = max(7, int(cote * 0.091))
            police_nom = QFont(
                self.police_principale,
                taille_police,
                QFont.Weight.DemiBold,
            )
            largeur_texte = rect_plaque.width() * 0.92

            while taille_police > 6:
                police_nom.setPointSize(taille_police)
                painter.setFont(police_nom)
                if (
                    painter.fontMetrics().horizontalAdvance(self.nom_pays)
                    <= largeur_texte
                ):
                    break
                taille_police -= 1

            police_nom.setPointSize(max(6, taille_police))
            painter.setFont(police_nom)
            painter.setPen(QColor("#454640"))
            painter.drawText(
                rect_plaque,
                Qt.AlignmentFlag.AlignCenter,
                self.nom_pays,
            )

        finally:
            painter.restore()

    # 1.7 -- Ornements discrets des angles ------------------------------------

    @staticmethod
    def _dessiner_ornements_angles(painter, rect, couleur, echelle=1.0):
        """Ajoute un petit motif de filet courbe dans les quatre angles."""

        longueur = min(rect.width(), rect.height()) * 0.052 * echelle
        if longueur < 1.5:
            return

        pen = QPen(couleur)
        pen.setWidthF(max(0.55, longueur * 0.12))
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.save()
        try:
            painter.setPen(pen)
            painter.setBrush(Qt.BrushStyle.NoBrush)

            coins = (
                (rect.left(), rect.top(), 1, 1),
                (rect.right(), rect.top(), -1, 1),
                (rect.left(), rect.bottom(), 1, -1),
                (rect.right(), rect.bottom(), -1, -1),
            )

            for x, y, sens_x, sens_y in coins:
                painter.save()
                try:
                    painter.translate(x, y)
                    painter.scale(sens_x, sens_y)

                    motif = QPainterPath()
                    motif.moveTo(0, longueur)
                    motif.quadTo(0, 0, longueur, 0)
                    motif.moveTo(longueur * 0.28, longueur * 0.76)
                    motif.quadTo(
                        longueur * 0.28,
                        longueur * 0.28,
                        longueur * 0.76,
                        longueur * 0.28,
                    )
                    painter.drawPath(motif)

                    rayon = max(0.45, longueur * 0.075)
                    painter.drawEllipse(
                        QRectF(
                            longueur * 0.78 - rayon,
                            longueur * 0.78 - rayon,
                            rayon * 2,
                            rayon * 2,
                        )
                    )
                finally:
                    painter.restore()
        finally:
            painter.restore()

    # 1.8 -- Affichage du texte sur plusieurs lignes ---------------------------

    def _dessiner_texte_wrap(self, painter, rect, texte):
        """
        Découpe `texte` en lignes qui tiennent dans la largeur de `rect`.
        """

        metrics = painter.fontMetrics()
        largeur_max = rect.width() - 0.2

        mots = texte.split()
        lignes = []
        ligne_courante = ""

        for mot in mots:

            essai = f"{ligne_courante} {mot}".strip()

            if metrics.horizontalAdvance(essai) <= largeur_max:
                ligne_courante = essai

            else:
                if ligne_courante:
                    lignes.append(ligne_courante)

                ligne_courante = mot

        if ligne_courante:
            lignes.append(ligne_courante)

        if not lignes:
            lignes = [""]

        hauteur_ligne = metrics.height()
        hauteur_totale = hauteur_ligne * len(lignes)

        y_depart = rect.y() + max(0.0, (rect.height() - hauteur_totale) / 2)

        for i, ligne in enumerate(lignes):

            rect_ligne = QRectF(
                rect.x(), y_depart + i * hauteur_ligne, rect.width(), hauteur_ligne
            )

            painter.drawText(rect_ligne, Qt.AlignmentFlag.AlignCenter, ligne)
