################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_3                                #
# Onglet 4.3.3 – Suggestions de nouvelles destinations – Titre                 #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import random

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPainterPath, QPen
from PyQt6.QtWidgets import QSizePolicy, QWidget

from _4_Interface._4_1_Onglets.onglet_4.onglet_4_3.onglet_4_3_8_dessin import (
    ajuster_texte,
    degrade,
    degrade_vertical,
    dessiner_ombre,
    dessiner_reflet,
    dessiner_rivet,
    police_titre,
)


# 1 -- Classe de titre des recommandations -------------------------------------


class TitreRecommandations(QWidget):
    """
    Panneau de gare ancien composé d'un cadre en bois et d'une plaque
    métallique émaillée, suspendu à la marquise par deux tringles.
    """

    HAUTEUR_TRINGLES = 28
    HAUTEUR_PANNEAU = 72
    MARGE = 5
    EPAISSEUR_CADRE = 9

    def __init__(self, texte: str, parent=None):
        """Crée le panneau de titre avec ses dimensions."""
        super().__init__(parent)

        self.texte = texte

        self.setFixedHeight(self.HAUTEUR_TRINGLES + self.HAUTEUR_PANNEAU + 8)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

    # --------------------------------------------------------------------------
    # Dessin
    # --------------------------------------------------------------------------

    def paintEvent(self, event):
        """Dessine les tringles, le cadre en bois, la plaque et le texte."""

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        cadre = QRectF(
            self.MARGE,
            self.HAUTEUR_TRINGLES,
            self.width() - 2 * self.MARGE,
            self.HAUTEUR_PANNEAU,
        )
        e = self.EPAISSEUR_CADRE
        plaque = cadre.adjusted(e, e, -e, -e)

        dessiner_ombre(painter, cadre, rayon=5, diffusion=5, decalage=3, alpha=95)
        self._dessiner_tringles(painter, cadre)
        self._dessiner_cadre(painter, cadre)
        self._dessiner_plaque(painter, plaque)

    def _dessiner_tringles(self, painter: QPainter, cadre: QRectF):
        """Relie le panneau à la marquise."""

        for proportion in (0.14, 0.86):

            x = cadre.left() + cadre.width() * proportion
            tringle = QRectF(x - 2, 0, 4, cadre.top() + 2)
            painter.setPen(QPen(QColor("#1B2F2A"), 0.6))
            painter.setBrush(
                degrade(
                    tringle.topLeft(),
                    tringle.topRight(),
                    (0.0, "#24403A"),
                    (0.4, "#6A8F84"),
                    (1.0, "#1B2F2A"),
                )
            )
            painter.drawRect(tringle)
            painter.drawRoundedRect(QRectF(x - 9, cadre.top() - 4, 18, 6), 1.5, 1.5)

    def _dessiner_cadre(self, painter: QPainter, cadre: QRectF):
        """Dessine le cadre en bois, son veinage et ses assemblages d'angle."""

        contour = QPainterPath()
        contour.addRoundedRect(cadre, 5, 5)

        painter.setPen(QPen(QColor("#3D2819"), 1.4))
        painter.setBrush(
            degrade_vertical(
                cadre,
                (0.00, "#97704A"),
                (0.20, "#6F482A"),
                (0.55, "#805738"),
                (0.82, "#59381F"),
                (1.00, "#755033"),
            )
        )
        painter.drawPath(contour)

        painter.save()
        painter.setClipPath(contour)

        # Veines ondulées des deux traverses, à graine fixe
        alea = random.Random(7)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        for haut in (cadre.top(), cadre.bottom() - self.EPAISSEUR_CADRE):
            for i in range(3):
                y = haut + 2.2 + i * 2.4
                veine = QPainterPath(QPointF(cadre.left(), y))
                x = cadre.left()
                while x < cadre.right():
                    pas = alea.uniform(60, 130)
                    veine.quadTo(
                        QPointF(x + pas / 2, y + alea.uniform(-1.8, 1.8)),
                        QPointF(x + pas, y),
                    )
                    x += pas
                painter.setPen(QPen(QColor(47, 29, 18, alea.randint(45, 90)), 0.8))
                painter.drawPath(veine)

        # Coupes d'onglet
        e = self.EPAISSEUR_CADRE
        painter.setPen(QPen(QColor(35, 21, 12, 150), 0.9))
        for coin, dx, dy in (
            (cadre.topLeft(), e, e),
            (cadre.topRight(), -e, e),
            (cadre.bottomLeft(), e, -e),
            (cadre.bottomRight(), -e, -e),
        ):
            painter.drawLine(coin, coin + QPointF(dx, dy))

        painter.restore()

    def _dessiner_plaque(self, painter: QPainter, plaque: QRectF):
        """Dessine la plaque émaillée, ses rivets, son filet et le titre."""

        painter.setPen(QPen(QColor("#15252D"), 1.3))
        painter.setBrush(
            degrade_vertical(
                plaque,
                (0.00, "#456478"),
                (0.15, "#345267"),
                (0.55, "#294456"),
                (1.00, "#182F3C"),
            )
        )
        painter.drawRoundedRect(plaque, 2.5, 2.5)
        dessiner_reflet(painter, plaque.adjusted(2, 2, -2, -2), 2, alpha=34)

        for x in (plaque.left() + 9, plaque.right() - 9):
            for y in (plaque.top() + 9, plaque.bottom() - 9):
                dessiner_rivet(painter, QPointF(x, y), 3.0)

        # Double filet autour du texte
        painter.setBrush(Qt.BrushStyle.NoBrush)
        for retrait, epaisseur, alpha in ((0, 1.1, 190), (3, 0.6, 120)):
            painter.setPen(QPen(QColor(230, 224, 202, alpha), epaisseur))
            painter.drawRect(
                plaque.adjusted(17 + retrait, 7 + retrait, -17 - retrait, -7 - retrait)
            )

        # Titre
        zone = plaque.adjusted(34, 0, -34, 0)
        texte = ajuster_texte(
            painter,
            texte=self.texte,
            famille=police_titre(),
            largeur=zone.width(),
            taille_max=18,
            taille_min=9,
        )
        painter.setPen(QColor(0, 0, 0, 110))
        painter.drawText(zone.translated(0, 1.2), Qt.AlignmentFlag.AlignCenter, texte)
        painter.setPen(QColor("#F2ECD7"))
        painter.drawText(zone, Qt.AlignmentFlag.AlignCenter, texte)
