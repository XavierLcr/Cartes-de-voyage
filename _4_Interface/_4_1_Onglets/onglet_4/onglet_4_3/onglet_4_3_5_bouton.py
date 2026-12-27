################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_3                                #
# Onglet 4.3.5 – Bouton des recommandations                                    #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QEasingCurve, QPointF, QRectF, Qt, QVariantAnimation
from PyQt6.QtGui import QColor, QPainter, QPen, QRadialGradient
from PyQt6.QtWidgets import QPushButton, QSizePolicy

from _0_Utilitaires._0_3_fonctions_utiles_pyqt6 import _QColor_avec_alpha
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_3.onglet_4_3_8_dessin import (
    RIVET_LAITON,
    ajuster_texte,
    degrade_vertical,
    dessiner_ombre,
    dessiner_reflet,
    dessiner_rivet,
    police_titre,
)


# 1 -- Bouton de recommandation ------------------------------------------------


class BoutonRecommandation(QPushButton):
    """
    Bouton inspiré des commandes anciennes de gare :
    cadre en laiton, plaque émaillée sombre et léger relief.

    Deux feux encadrent le libellé et suivent le train du décor : rouges à
    quai, orange au survol, verts pendant le calcul, lorsque le train roule et
    que le bouton est désactivé.
    """

    FEU_VERT = "#5FD98A"
    FEU_ORANGE = "#FFB03B"
    FEU_ROUGE = "#F0604D"

    def __init__(self, fonction_traduction, parent=None):
        """Crée le bouton et son animation de survol."""
        super().__init__(parent)

        self.fonction_traduction = fonction_traduction

        self.setFixedHeight(56)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        # Le bouton est entièrement dessiné par cette classe.
        self.setFlat(True)
        self.setStyleSheet(
            "QPushButton { background: transparent; border: none; padding: 0px; }"
        )

        # Animation du survol, entre 0 et 1
        self._survol = 0.0
        self._animation_survol = QVariantAnimation(self)
        self._animation_survol.setDuration(180)
        self._animation_survol.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._animation_survol.valueChanged.connect(self._mettre_a_jour_survol)

    # --------------------------------------------------------------------------
    # Langue
    # --------------------------------------------------------------------------

    def set_langue(self):
        """Actualise le libellé et l'infobulle avec la langue courante."""
        self.setText(self.fonction_traduction("bouton_recommandations"))
        self.setToolTip(self.fonction_traduction("recommandation_passeport"))

    # --------------------------------------------------------------------------
    # Animation
    # --------------------------------------------------------------------------

    def _mettre_a_jour_survol(self, valeur):
        """Applique une valeur d'animation entre 0 et 1 et redessine le bouton."""
        self._survol = float(valeur)
        self.update()

    def _animer_survol(self, destination: float):
        """Lance ou remplace l'animation vers la valeur de survol demandée."""
        self._animation_survol.stop()
        self._animation_survol.setStartValue(self._survol)
        self._animation_survol.setEndValue(destination)
        self._animation_survol.start()

    def enterEvent(self, event):
        self._animer_survol(1.0)
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._animer_survol(0.0)
        super().leaveEvent(event)

    # --------------------------------------------------------------------------
    # Dessin
    # --------------------------------------------------------------------------

    def paintEvent(self, event):
        """Dessine le bouton selon son survol, son appui et son activation."""

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # isDown() couvre la souris comme la barre d'espace.
        enfonce = self.isDown()
        actif = self.isEnabled()
        survol = self._survol if actif else 0.0

        cadre = QRectF(4, 4, self.width() - 8, self.height() - 10)
        if enfonce:
            cadre.translate(0, 2)
        else:
            dessiner_ombre(painter, cadre, rayon=8, diffusion=4, decalage=2.5, alpha=90)

        # Cadre en laiton
        painter.setPen(QPen(QColor("#533819"), 1.2))
        clarte = round(100 + 14 * survol)
        painter.setBrush(
            degrade_vertical(
                cadre,
                (0.00, QColor("#C89B4C").lighter(clarte)),
                (0.22, QColor("#855E26").lighter(clarte)),
                (0.50, QColor("#D0A450").lighter(clarte)),
                (0.78, QColor("#855E26").lighter(clarte)),
                (1.00, "#4B3113"),
            )
        )
        painter.drawRoundedRect(cadre, 8, 8)

        # Plaque émaillée centrale
        plaque = cadre.adjusted(7, 6, -7, -6)
        painter.setPen(QPen(QColor("#10221F"), 1.0))
        painter.setBrush(
            degrade_vertical(plaque, (0.0, "#182D29"), (1.0, "#0D1E1C"))
            if enfonce or not actif
            else degrade_vertical(
                plaque, (0.0, "#2C5047"), (0.45, "#1F3F39"), (1.0, "#122A27")
            )
        )
        painter.drawRoundedRect(plaque, 5, 5)
        dessiner_reflet(
            painter, plaque.adjusted(2, 2, -2, -2), 4, alpha=round(22 + 22 * survol)
        )

        # Filet intérieur, plus marqué au survol ou au clavier
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor(208, 164, 80, round(75 + 110 * survol)), 0.9))
        painter.drawRoundedRect(plaque.adjusted(4, 4, -4, -4), 3, 3)

        # Vis du cadre et feux
        for x in (cadre.left() + 3.7, cadre.right() - 3.7):
            dessiner_rivet(
                painter, QPointF(x, cadre.center().y()), 2.2, RIVET_LAITON, fente=True
            )
        for x in (plaque.left() + 21, plaque.right() - 21):
            self._dessiner_feu(
                painter,
                QPointF(x, plaque.center().y()),
                self._couleur_feu(),
                intensite=0.65 + 0.35 * survol if actif else 1.0,
            )

        # Libellé gravé ; pendant le calcul, l'annonce de départ le remplace.
        zone = plaque.adjusted(40, 0, -40, 0)
        texte = ajuster_texte(
            painter,
            texte=(
                self.text()
                if actif
                else self.fonction_traduction("recommandation_passeport")
            ),
            famille=police_titre(),
            largeur=zone.width(),
            taille_max=13,
            taille_min=8,
        )
        painter.setPen(QColor(0, 0, 0, 110))
        painter.drawText(zone.translated(0, 1), Qt.AlignmentFlag.AlignCenter, texte)
        painter.setPen(QColor("#D7C9A7" if enfonce else "#F3E9CD"))
        painter.drawText(zone, Qt.AlignmentFlag.AlignCenter, texte)

    def _couleur_feu(self) -> QColor:
        """Couleur des feux, avec un fondu du rouge à l'orange au survol."""

        if not self.isEnabled():
            return QColor(self.FEU_VERT)

        rouge, orange = QColor(self.FEU_ROUGE), QColor(self.FEU_ORANGE)
        return QColor(
            *(
                round(r + (o - r) * self._survol)
                for r, o in zip(rouge.getRgb()[:3], orange.getRgb()[:3])
            )
        )

    @staticmethod
    def _dessiner_feu(
        painter: QPainter, centre: QPointF, couleur: QColor, intensite: float
    ):
        """Dessine un feu ferroviaire allumé et son halo."""

        halo = QRadialGradient(centre, 15)
        halo.setColorAt(0.0, _QColor_avec_alpha(couleur, round(130 * intensite)))
        halo.setColorAt(1.0, _QColor_avec_alpha(couleur, 0))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(halo)
        painter.drawEllipse(centre, 15, 15)

        optique = QRadialGradient(centre, 5.2, centre - QPointF(1.5, 1.5))
        optique.setColorAt(0.0, couleur.lighter(150))
        optique.setColorAt(0.5, couleur)
        optique.setColorAt(1.0, couleur.darker(190))
        painter.setPen(QPen(QColor("#A47D3B"), 1.3))
        painter.setBrush(optique)
        painter.drawEllipse(centre, 5.2, 5.2)
