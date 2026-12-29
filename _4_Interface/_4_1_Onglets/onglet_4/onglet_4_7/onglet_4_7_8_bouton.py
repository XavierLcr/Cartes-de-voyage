################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_7                                #
# Onglet 4.7.8 – Bouton de création du portrait                                #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math

from PyQt6.QtCore import QEasingCurve, QPointF, QRectF, Qt, QTimer, QVariantAnimation
from PyQt6.QtGui import QColor, QFont, QPainter, QPen, QPolygonF
from PyQt6.QtWidgets import QPushButton, QSizePolicy

from _4_Interface._4_1_Onglets.onglet_4.onglet_4_3.onglet_4_3_8_dessin import (
    ajuster_texte,
    dessiner_ombre,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_7.onglet_4_7_1_style_parchemin import (
    LAITON,
    LAITON_CLAIR,
    LAITON_SOMBRE,
    LISSAGE,
    laiton,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_7.onglet_4_7_4_decor import (
    dessiner_cuir,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_7.onglet_4_7_5_pages import (
    police_livre,
)


# 1 -- Bouton ------------------------------------------------------------------


class BoutonPortrait(QPushButton):
    """Plaque de cuir prune sertie de laiton, entre deux roses des vents.

    Les roses font un huitième de tour au survol. Pendant l'attente, elles
    tournent lentement et le bouton, désactivé, annonce la durée du travail.
    """

    HAUTEUR = 50

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setFixedHeight(self.HAUTEUR)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        # Le bouton est entièrement dessiné par cette classe.
        self.setFlat(True)
        self.setStyleSheet(
            "QPushButton { background: transparent; border: none; padding: 0px; }"
        )

        self._texte_attente = ""

        # Animation du survol, entre 0 et 1
        self._survol = 0.0
        self._animation_survol = QVariantAnimation(self)
        self._animation_survol.setDuration(260)
        self._animation_survol.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._animation_survol.valueChanged.connect(self._mettre_a_jour_survol)

        # Rotation des roses pendant l'attente, en degrés
        self._rotation = 0.0
        self._minuteur = QTimer(self)
        self._minuteur.setInterval(40)
        self._minuteur.timeout.connect(self._tourner)

    # 1.1 -- État --------------------------------------------------------------

    def set_textes(self, texte: str, texte_attente: str) -> None:
        """Actualise le libellé et l'annonce de l'attente."""

        self._texte_attente = texte_attente
        self.setText(texte)
        self.update()

    def set_attente(self, attente: bool) -> None:
        """Bloque le bouton pendant la création du portrait."""

        self.setEnabled(not attente)
        if attente:
            self._animer_survol(0.0)
            self._minuteur.start()
        self.update()

    def _tourner(self) -> None:
        """Fait tourner les roses, qui s'arrêtent sur une position droite."""

        self._rotation += 1.1
        if self.isEnabled() and self._rotation % 90 < 1.1:
            self._rotation = 0.0
            self._minuteur.stop()
        if self.isVisible():
            self.update()

    # 1.2 -- Survol ------------------------------------------------------------

    def _mettre_a_jour_survol(self, valeur) -> None:
        self._survol = float(valeur)
        self.update()

    def _animer_survol(self, destination: float) -> None:
        """Lance ou remplace l'animation vers la valeur de survol demandée."""

        self._animation_survol.stop()
        self._animation_survol.setStartValue(self._survol)
        self._animation_survol.setEndValue(destination)
        self._animation_survol.start()

    def enterEvent(self, event):
        if self.isEnabled():
            self._animer_survol(1.0)
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._animer_survol(0.0)
        super().leaveEvent(event)

    # 1.3 -- Dessin ------------------------------------------------------------

    def paintEvent(self, event):
        """Dessine le bouton selon son survol, son appui et son activation."""

        painter = QPainter(self)
        painter.setRenderHints(LISSAGE)

        actif = self.isEnabled()
        enfonce = self.isDown()
        eclat = max(self._survol, float(self.hasFocus()) * 0.6) if actif else 0.0

        cadre = QRectF(3, 2, self.width() - 6, self.height() - 7)
        if enfonce:
            cadre.translate(0, 2)
        else:
            dessiner_ombre(
                painter, cadre, rayon=9, diffusion=4, decalage=2.5, alpha=120
            )

        # Sertissure de laiton puis cuir
        painter.setPen(QPen(QColor("#4F3510"), 0.9))
        painter.setBrush(laiton(cadre, clarte=round(100 + 10 * eclat)))
        painter.drawRoundedRect(cadre, 9, 9)
        cuir = cadre.adjusted(3, 3, -3, -3)
        dessiner_cuir(
            painter,
            cuir,
            6.5,
            self.devicePixelRatioF(),
            clarte=round((92 if enfonce or not actif else 108) + 16 * eclat),
        )
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor(24, 8, 30, 170), 1.2))
        painter.drawRoundedRect(cuir, 6.5, 6.5)

        # Couture
        fil = QPen(
            QColor(214, 184, 226, round(120 + 90 * eclat)),
            1.1,
            cap=Qt.PenCapStyle.RoundCap,
        )
        fil.setDashPattern([3.0, 3.0])
        painter.setPen(fil)
        painter.drawRoundedRect(cuir.adjusted(4, 4, -4, -4), 4, 4)

        # Roses des vents, symétriques
        for sens, x in ((1, cuir.left() + 24), (-1, cuir.right() - 24)):
            self._dessiner_rose(
                painter,
                QPointF(x, cuir.center().y()),
                12.0 + eclat,
                sens * (self._rotation + 45 * self._survol),
            )

        # Libellé doré
        zone = cuir.adjusted(46, 0, -46, 0)
        texte = ajuster_texte(
            painter,
            texte=self.text() if actif else self._texte_attente,
            famille=police_livre(),
            largeur=zone.width(),
            taille_max=14 if actif else 11,
            taille_min=8,
            graisse=QFont.Weight.Bold if actif else QFont.Weight.Normal,
        )
        painter.setPen(QColor(20, 6, 26, 190))
        painter.drawText(zone.translated(0, 1.2), Qt.AlignmentFlag.AlignCenter, texte)
        painter.setPen(QColor("#FFF1CC" if actif else "#EBDDC0"))
        painter.drawText(zone, Qt.AlignmentFlag.AlignCenter, texte)

    @staticmethod
    def _dessiner_rose(
        painter: QPainter, centre: QPointF, rayon: float, angle: float
    ) -> None:
        """Rose des vents dorée à huit branches."""

        painter.save()
        painter.translate(centre)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor(LAITON), 0.9))
        painter.drawEllipse(QPointF(0, 0), rayon * 0.62, rayon * 0.62)
        painter.rotate(angle)
        painter.setPen(Qt.PenStyle.NoPen)
        for longueur, depart in ((0.70, 45), (1.0, 0)):
            for i in range(4):
                a = math.radians(depart + 90 * i)
                pointe = QPointF(math.sin(a), -math.cos(a)) * rayon * longueur
                for cote, teinte in ((-1, LAITON_CLAIR), (1, LAITON_SOMBRE)):
                    b = a + cote * math.pi / 4
                    creux = QPointF(math.sin(b), -math.cos(b)) * rayon * 0.24
                    painter.setBrush(QColor(teinte))
                    painter.drawPolygon(QPolygonF([QPointF(0, 0), creux, pointe]))
        painter.restore()
