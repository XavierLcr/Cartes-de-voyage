################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_2                                #
# Onglet 4.2.1 – Titre d'un classement                                         #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import Qt, QPointF, QRectF
from PyQt6.QtGui import QPainter, QPen
from PyQt6.QtWidgets import QWidget

from _0_Utilitaires._0_02_couleurs import degrade
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_2.onglet_4_2_5_decor import (
    BLEU,
    IVOIRE_BAS,
    IVOIRE_HAUT,
    LISSAGE,
    OR,
    OR_SOMBRE,
    boiserie,
    dessiner_soleil,
    ecrire,
)


# 1 -- Classe de création du titre ---------------------------------------------


class TitreClassement(QWidget):
    """Cartouche de titre : ivoire, filets dorés et soleil."""

    def __init__(self, titre, sous_titre="", parent=None):
        super().__init__(parent)
        self.titre = titre
        self.sous_titre = sous_titre
        self.setFixedHeight(54)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHints(LISSAGE)
        w, h = float(self.width()), float(self.height())

        painter.setPen(QPen(OR, 1.4))
        painter.setBrush(
            degrade(QPointF(0, 0), QPointF(0, h), (0.0, IVOIRE_HAUT), (1.0, IVOIRE_BAS))
        )
        painter.drawPath(boiserie(QRectF(1.5, 1.5, w - 3, h - 3), 9))
        painter.setPen(QPen(OR, 0.7))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(boiserie(QRectF(5.5, 5.5, w - 11, h - 11), 7))

        dessiner_soleil(painter, QPointF(h * 0.68, h / 2), h * 0.33)

        # Titre et sous-titre, centrés verticalement ensemble.
        x = h * 1.2
        largeur = max(1.0, w - x - 16)
        gauche = Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft
        zone_titre = QRectF(x, 0, largeur, h)
        if self.sous_titre:
            zone_titre = QRectF(x, h * 0.14, largeur, h * 0.42)
            ecrire(
                painter,
                QRectF(x, h * 0.56, largeur, h * 0.28),
                self.sous_titre,
                h * 0.22,
                OR_SOMBRE,
                gras=False,
                italique=True,
                alignement=gauche,
            )
        ecrire(
            painter,
            zone_titre,
            self.titre,
            h * 0.38,
            BLEU,
            minimum=11,
            alignement=gauche,
        )
