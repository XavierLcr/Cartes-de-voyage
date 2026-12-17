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
from PyQt6.QtGui import (
    QPainter,
    QColor,
    QFont,
    QLinearGradient,
    QPainterPath,
    QPen,
)
from PyQt6.QtWidgets import (
    QWidget,
    QGraphicsDropShadowEffect,
    QSizePolicy,
)

from _0_Utilitaires._0_3_fonctions_utiles_pyqt6 import (
    _trouver_police_disponible,
    _QColor_avec_alpha,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_2.onglet_4_2_1_style_visuel import (
    ThemeCarteClassement,
)

# 1 -- Widget de création de la bulle associée à un pays donné -----------------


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
        style,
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

        # Thème
        self.theme = style

        # Police principale
        self.police_principale = _trouver_police_disponible(
            [
                "CormorantGaramond",
                "Fredoka",
                "Quicksand",
                "Century Gothic",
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

        # Ombre portée
        self._ombre_effet = QGraphicsDropShadowEffect(self)
        self._ombre_effet.setBlurRadius(28)
        self._ombre_effet.setOffset(0, 8)
        self._ombre_effet.setColor(self.theme.ombre)
        self.setGraphicsEffect(self._ombre_effet)

        # Animation du retournement
        self._animation_rotation = QVariantAnimation(self)
        self._animation_rotation.setDuration(400)
        self._animation_rotation.setStartValue(0.0)
        self._animation_rotation.setEndValue(180.0)
        self._animation_rotation.setEasingCurve(QEasingCurve.Type.InOutCubic)
        self._animation_rotation.valueChanged.connect(self._actualiser_angle)

        # Minuteur de retour automatique
        self._minuteur_retour = QTimer(self)
        self._minuteur_retour.setSingleShot(True)
        self._minuteur_retour.timeout.connect(self._retourner_face_avant)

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

    # 1.2 -- Gestion du thème --------------------------------------------------

    def set_style(self, style, nuances, teintes):
        """Met à jour le thème de couleurs."""

        self.theme = ThemeCarteClassement(
            style=style,
            nuances=nuances,
            teinte=teintes,
            limite_essais=20,
        )

        self._ombre_effet.setColor(self.theme.ombre)
        self.update()

    # 1.3 -- Gestion de l'animation --------------------------------------------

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

    # 1.4 -- Gestion des événements souris -------------------------------------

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
        """Verrouille ou déverrouille l'affichage de l'illustration."""

        if self.autoriser_rotation and event.button() == Qt.MouseButton.LeftButton:

            self._retour_verrouille = not self._retour_verrouille

            if self._retour_verrouille:
                self._animer_rotation(180)
                self._demarrer_minuteur_retour()

            else:
                self._minuteur_retour.stop()
                self._animer_rotation(0)

            event.accept()
            return

        super().mousePressEvent(event)

    # 1.5 -- Dessin général ----------------------------------------------------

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

    # 1.6 -- Face avant : classement ------------------------------------------

    def _dessiner_face_avant(self, painter):

        w, h = self.width(), self.height()

        # --- carte à coins arrondis ---
        rect_carte = QRectF(0, 0, w, h).adjusted(2, 2, -2, -2)

        rayon = min(20, min(w, h) * 0.14)

        chemin_carte = QPainterPath()
        chemin_carte.addRoundedRect(
            rect_carte,
            rayon,
            rayon,
        )

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(self.theme.fond)
        painter.drawPath(chemin_carte)

        # Liseré discret
        pen_contour = QPen(self.theme.badge_debut)
        pen_contour.setWidthF(1.1)
        pen_contour.setColor(_QColor_avec_alpha(self.theme.badge_debut, 60))

        painter.setPen(pen_contour)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(chemin_carte)

        painter.setClipPath(chemin_carte)

        # Reflet glacé
        degrade_reflet = QLinearGradient(0, 0, 0, h * 0.5)
        degrade_reflet.setColorAt(
            0.0,
            _QColor_avec_alpha(QColor("#FFFFFF"), 40),
        )
        degrade_reflet.setColorAt(
            1.0,
            _QColor_avec_alpha(QColor("#FFFFFF"), 0),
        )

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(degrade_reflet)
        painter.drawRect(QRectF(0, 0, w, h * 0.5))

        cote = min(w, h)

        # --- badge de rang ---
        rayon_badge = cote * 0.17
        centre_badge_y = h * 0.24

        rect_badge = QRectF(
            w / 2 - rayon_badge,
            centre_badge_y - rayon_badge,
            rayon_badge * 2,
            rayon_badge * 2,
        )

        # Ombre du badge
        rect_ombre_badge = rect_badge.translated(
            0,
            rayon_badge * 0.12,
        )

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(_QColor_avec_alpha(QColor("#000000"), 35))
        painter.drawEllipse(rect_ombre_badge)

        # Dégradé du badge
        degrade = QLinearGradient(
            rect_badge.topLeft(),
            rect_badge.bottomRight(),
        )
        degrade.setColorAt(
            0.0,
            self.theme.badge_debut,
        )
        degrade.setColorAt(
            1.0,
            self.theme.badge_fin,
        )

        painter.setBrush(degrade)
        painter.drawEllipse(rect_badge)

        # Anneau clair
        pen_anneau = QPen(_QColor_avec_alpha(QColor("#FFFFFF"), 90))
        pen_anneau.setWidthF(max(1.0, rayon_badge * 0.06))

        painter.setPen(pen_anneau)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawEllipse(rect_badge.adjusted(1, 1, -1, -1))

        # Numéro du classement
        police_badge = QFont(
            self.police_principale,
            max(7, int(rayon_badge * 0.62)),
            QFont.Weight.Bold,
        )

        painter.setFont(police_badge)
        painter.setPen(QColor("#FFFFFF"))
        painter.drawText(
            rect_badge,
            Qt.AlignmentFlag.AlignCenter,
            self.classement,
        )

        # --- nom du pays ---
        police_nom = QFont(
            self.police_principale,
            max(8, int(cote * 0.09)),
            QFont.Weight.DemiBold,
        )

        painter.setFont(police_nom)
        painter.setPen(self.theme.texte)

        rect_nom = QRectF(
            w * 0.06,
            h * 0.46,
            w * 0.88,
            h * 0.26,
        )

        self._dessiner_texte_wrap(
            painter,
            rect_nom,
            self.nom_pays,
        )

        # --- pourcentage ---
        police_pct = QFont(
            self.police_principale,
            max(7, int(cote * 0.075)),
        )

        painter.setFont(police_pct)
        painter.setPen(self.theme.sous_texte)

        rect_pct = QRectF(
            w * 0.06,
            h * 0.77,
            w * 0.88,
            h * 0.13,
        )

        painter.drawText(
            rect_pct,
            Qt.AlignmentFlag.AlignCenter,
            self.pct_label,
        )

        # --- mini barre de progression ---
        largeur_barre = w * 0.7
        hauteur_barre = max(3.0, h * 0.028)

        x_barre = (w - largeur_barre) / 2
        y_barre = h * 0.92

        rect_barre_fond = QRectF(
            x_barre,
            y_barre,
            largeur_barre,
            hauteur_barre,
        )

        chemin_fond = QPainterPath()
        chemin_fond.addRoundedRect(
            rect_barre_fond,
            hauteur_barre / 2,
            hauteur_barre / 2,
        )

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(_QColor_avec_alpha(self.theme.sous_texte, 45))
        painter.drawPath(chemin_fond)

        largeur_remplie = largeur_barre * (self._pct_valeur / 100.0)

        if largeur_remplie > 0:

            rect_barre_remplie = QRectF(
                x_barre,
                y_barre,
                largeur_remplie,
                hauteur_barre,
            )

            chemin_remplie = QPainterPath()
            chemin_remplie.addRoundedRect(
                rect_barre_remplie,
                hauteur_barre / 2,
                hauteur_barre / 2,
            )

            degrade_barre = QLinearGradient(
                rect_barre_remplie.topLeft(),
                rect_barre_remplie.topRight(),
            )

            degrade_barre.setColorAt(
                0.0,
                self.theme.badge_debut,
            )
            degrade_barre.setColorAt(
                1.0,
                self.theme.badge_fin,
            )

            painter.setBrush(degrade_barre)
            painter.drawPath(chemin_remplie)

    # 1.7 -- Face arrière : illustration du pays -------------------------------

    def _dessiner_face_arriere(self, painter):

        w, h = self.width(), self.height()

        # Carte à coins arrondis
        rect_carte = QRectF(0, 0, w, h).adjusted(2, 2, -2, -2)
        rayon = min(20, min(w, h) * 0.14)

        chemin_carte = QPainterPath()
        chemin_carte.addRoundedRect(
            rect_carte,
            rayon,
            rayon,
        )

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(self.theme.fond)
        painter.drawPath(chemin_carte)

        # Contour
        pen_contour = QPen(_QColor_avec_alpha(self.theme.badge_debut, 60))
        pen_contour.setWidthF(1.1)

        painter.setPen(pen_contour)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(chemin_carte)

        painter.save()

        try:
            painter.setClipPath(chemin_carte)

            # Reflet discret
            degrade_reflet = QLinearGradient(0, 0, 0, h * 0.45)
            degrade_reflet.setColorAt(
                0.0,
                _QColor_avec_alpha(QColor("#FFFFFF"), 35),
            )
            degrade_reflet.setColorAt(
                1.0,
                _QColor_avec_alpha(QColor("#FFFFFF"), 0),
            )

            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(degrade_reflet)
            painter.drawRect(QRectF(0, 0, w, h * 0.45))

            # Illustration
            if self.fonction_icone is not None:

                taille_icone = min(w * 0.76, h * 0.65)
                centre_icone = QPointF(w / 2, h * 0.43)

                self.fonction_icone(painter, centre_icone, taille_icone)

            # Nom du pays
            police_nom = QFont(
                self.police_principale,
                max(9, int(min(w, h) * 0.10)),
                QFont.Weight.DemiBold,
            )

            painter.setFont(police_nom)
            painter.setPen(self.theme.texte)

            rect_nom = QRectF(
                w * 0.06,
                h * 0.77,
                w * 0.88,
                h * 0.15,
            )

            painter.drawText(rect_nom, Qt.AlignmentFlag.AlignCenter, self.nom_pays)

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
