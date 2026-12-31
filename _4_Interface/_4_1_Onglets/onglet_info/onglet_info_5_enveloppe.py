################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_info/                                       #
# Onglet d'informations – Enveloppe par avion, pour écrire un message          #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QPointF, QRectF, QSize, Qt
from PyQt6.QtGui import QColor, QFont, QLinearGradient, QPainter, QPainterPath, QPen
from PyQt6.QtWidgets import QAbstractButton, QSizePolicy

from _0_Utilitaires._0_20_textes import ajuster_texte, ecrire_lignes
from _0_Utilitaires._0_21_mouvement import Mouvement
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_dessin import (
    dessiner_cachet,
    melanger,
)
from _4_Interface._4_1_Onglets.onglet_info.onglet_info_1_banniere import ENCRE_ROUTE

BLEU_AVION = "#3F6FC4"  # liseré des enveloppes par avion, avec l'encre rouge


# 1 -- Enveloppe ---------------------------------------------------------------


class BoutonEnveloppe(QAbstractButton):
    """Enveloppe par avion : l'adresse au milieu, le timbre oblitéré à droite."""

    HAUTEUR = 58
    LARGEUR_MAX = 400
    LISERE = 5  # épaisseur du bord rayé
    PAS = 9  # largeur d'une rayure
    TIMBRE = QSize(25, 31)

    def __init__(self, couleurs: dict, adresse: str, parent=None):

        super().__init__(parent)
        self.couleurs = couleurs
        self.setText(adresse)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedHeight(self.HAUTEUR)
        self.setMaximumWidth(self.LARGEUR_MAX)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self._survol = Mouvement(self, duree=160)

    def sizeHint(self) -> QSize:
        """L'enveloppe prend la place disponible, jusqu'à sa largeur maximale."""

        return QSize(240, self.HAUTEUR)

    def set_couleurs(self, couleurs: dict):
        """Applique les couleurs renvoyées par ``couleurs_onglet``."""

        self.couleurs = couleurs
        self.update()

    def enterEvent(self, event):
        """L'enveloppe se soulève quand la souris arrive."""

        self._survol.aller(1)
        super().enterEvent(event)

    def leaveEvent(self, event):
        """L'enveloppe se repose quand la souris repart."""

        self._survol.aller(0)
        super().leaveEvent(event)

    # 1.1 -- Dessin ------------------------------------------------------------

    def paintEvent(self, event):
        """Dessine le papier, son liseré rayé, le timbre et l'adresse."""

        leve = 0.0 if self.isDown() else 1.5 * self._survol.valeur
        zone = QRectF(self.rect()).adjusted(1.5, 3, -1.5, -5).translated(0, -leve)
        sombre = self.couleurs["sombre"]
        papier = QColor("#D5DDF0" if sombre else "#FCFDFF")
        contour = QPainterPath()
        contour.addRoundedRect(zone, 5, 5)

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        for decalage, alpha in ((1.2 + leve, 34), (2.6 + 1.5 * leve, 18)):
            painter.fillPath(contour.translated(0, decalage), QColor(25, 32, 70, alpha))
        fond = QLinearGradient(zone.topLeft(), zone.bottomLeft())
        fond.setColorAt(0, papier)
        fond.setColorAt(1, melanger(papier, "#8FA3CC", 0.16))
        painter.fillPath(contour, fond)

        self._dessiner_lisere(painter, zone, contour)
        painter.setPen(QPen(melanger(papier, "#3B4A78", 0.35), 1))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(contour)
        if self.hasFocus():
            painter.setPen(QPen(self.couleurs["accent"], 1.6))
            painter.drawPath(contour)

        timbre = QRectF(
            zone.right() - self.LISERE - 7 - self.TIMBRE.width(),
            zone.center().y() - self.TIMBRE.height() / 2,
            self.TIMBRE.width(),
            self.TIMBRE.height(),
        )
        self._dessiner_timbre(painter, timbre)
        dessiner_cachet(
            painter,
            QPointF(timbre.left() - 3, timbre.center().y() + 4),
            rayon=11,
            angle=-10,
            couleur=QColor("#33406E"),
            alpha=120,
        )

        # -- Adresse -------------------------------------------------------------
        place = zone.adjusted(self.LISERE + 9, 0, 0, 0)
        place.setRight(timbre.left() - 27)
        fonte, lignes = ajuster_texte(
            self.text(),
            self.font(),
            place,
            tailles=(15, 14, 13, 12, 11, 10),
            graisse=QFont.Weight.Bold,
        )
        ecrire_lignes(
            painter,
            place,
            fonte,
            lignes,
            QColor("#26305A"),
            Qt.AlignmentFlag.AlignHCenter,
        )
        painter.end()

    def _dessiner_lisere(self, painter: QPainter, zone: QRectF, contour: QPainterPath):
        """Rayures rouges et bleues, tout autour de l'enveloppe."""

        interieur = QPainterPath()
        interieur.addRoundedRect(
            zone.adjusted(self.LISERE, self.LISERE, -self.LISERE, -self.LISERE), 2, 2
        )
        painter.save()
        painter.setClipPath(contour.subtracted(interieur))
        painter.setPen(Qt.PenStyle.NoPen)
        pente = zone.height() * 0.6
        nombre = int((zone.width() + pente) / self.PAS) + 2
        for i in range(0, nombre, 2):
            x = zone.left() - pente + i * self.PAS
            rayure = QPainterPath(QPointF(x, zone.bottom()))
            rayure.lineTo(x + pente, zone.top())
            rayure.lineTo(x + pente + self.PAS, zone.top())
            rayure.lineTo(x + self.PAS, zone.bottom())
            painter.fillPath(rayure, QColor((ENCRE_ROUTE, BLEU_AVION)[i // 2 % 2]))
        painter.restore()

    def _dessiner_timbre(self, painter: QPainter, zone: QRectF):
        """Petit timbre dentelé : la mer, une île et le soleil."""

        dents = QPainterPath()
        dents.addRect(zone)
        trous = QPainterPath()
        trous.setFillRule(Qt.FillRule.WindingFill)
        for longueur, horizontal in ((zone.width(), True), (zone.height(), False)):
            nombre = round(longueur / 4.2)
            for i in range(nombre + 1):
                pas = longueur * i / nombre
                for bord in (0, 1):
                    trous.addEllipse(
                        (
                            QPointF(
                                zone.left() + pas, zone.top() + bord * zone.height()
                            )
                            if horizontal
                            else QPointF(
                                zone.left() + bord * zone.width(), zone.top() + pas
                            )
                        ),
                        1.05,
                        1.05,
                    )
        dents = dents.subtracted(trous)
        painter.fillPath(dents.translated(0.5, 1), QColor(25, 32, 70, 60))
        painter.fillPath(dents, QColor("#FFFFFF"))

        image = zone.adjusted(3, 3, -3, -3)
        painter.save()
        painter.setClipRect(image)
        ciel = QLinearGradient(image.topLeft(), image.bottomLeft())
        ciel.setColorAt(0, QColor("#7FB4F0"))
        ciel.setColorAt(0.62, QColor("#D9E8FB"))
        painter.fillRect(image, ciel)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#FFD46B"))
        painter.drawEllipse(QPointF(image.right() - 5, image.top() + 6), 2.8, 2.8)
        mer = image.top() + image.height() * 0.62
        ile = QPainterPath(QPointF(image.left() + 1, mer + 1))
        ile.quadTo(
            QPointF(image.left() + 7, mer - 13), QPointF(image.left() + 13, mer + 1)
        )
        painter.fillPath(ile, QColor("#58A98C"))
        painter.fillRect(
            QRectF(image.left(), mer, image.width(), image.height()), QColor("#3E7CC8")
        )
        painter.setPen(QPen(QColor("#BFD9F7"), 0.9))
        for y, x in ((3, 2), (6, 7)):
            painter.drawLine(
                QPointF(image.left() + x, mer + y),
                QPointF(image.left() + x + 7, mer + y),
            )
        painter.restore()
