################################################################################
# Projet de cartes de voyage
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_2
# Onglet 4.2.1 – Widget de titre d'un classement
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import (
    QPainter,
    QColor,
    QFont,
    QFontMetricsF,
    QPen,
    QLinearGradient,
    QPainterPath,
)
from PyQt6.QtWidgets import QWidget

# Même palette que le podium.
OR = QColor("#C9A24B")
OR_CLAIR = QColor("#F3DC9A")
OR_SOMBRE = QColor("#8C6A24")
FOND_HAUT = QColor("#FFFEFA")  # blanc crème
FOND_BAS = QColor("#F6EFDD")  # ivoire
BLEU = QColor("#24386B")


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


# 1 -- Classe de création du titre ---------------------------------------------


class TitreClassement(QWidget):
    """Cartouche de titre : ivoire, filets dorés et soleil.

    Le paramètre style est ignoré ; il reste accepté pour que les appels
    existants continuent de fonctionner.
    """

    def __init__(self, titre, sous_titre="", parent=None):
        super().__init__(parent)
        self.titre = titre
        self.sous_titre = sous_titre
        self.setFixedHeight(72)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        w, h = float(self.width()), float(self.height())

        degrade = QLinearGradient(0, 0, 0, h)
        degrade.setColorAt(0, FOND_HAUT)
        degrade.setColorAt(1, FOND_BAS)
        painter.setPen(QPen(OR, 1.4))
        painter.setBrush(degrade)
        painter.drawPath(boiserie(QRectF(2, 2, w - 4, h - 4), 12))
        painter.setPen(QPen(OR, 0.7))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(boiserie(QRectF(7, 7, w - 14, h - 14), 9))

        # Soleil à gauche, à l'échelle de la hauteur.
        centre = QPointF(h * 0.62, h / 2)
        u = h / 100
        painter.save()
        painter.translate(centre)
        painter.setPen(QPen(OR, max(0.8, 1.2 * u)))
        for i in range(24):
            painter.drawLine(
                QPointF(0, -17 * u), QPointF(0, -(31 if i % 2 == 0 else 25) * u)
            )
            painter.rotate(15)
        painter.setPen(QPen(OR_SOMBRE, 1))
        painter.setBrush(OR)
        painter.drawEllipse(QPointF(0, 0), 14 * u, 14 * u)
        painter.setBrush(OR_CLAIR)
        painter.drawEllipse(QPointF(0, 0), 8 * u, 8 * u)
        painter.restore()

        # Titre et sous-titre, centrés verticalement ensemble.
        x = h * 1.15
        largeur = max(1.0, w - x - 18)
        if self.sous_titre:
            self._ligne(
                painter,
                QRectF(x, h * 0.20, largeur, h * 0.36),
                self.titre,
                h * 0.26,
                BLEU,
                True,
            )
            self._ligne(
                painter,
                QRectF(x, h * 0.56, largeur, h * 0.26),
                self.sous_titre,
                h * 0.17,
                OR_SOMBRE,
            )
        else:
            self._ligne(
                painter, QRectF(x, 0, largeur, h), self.titre, h * 0.28, BLEU, True
            )

    @staticmethod
    def _ligne(painter, rect, texte, taille, couleur, gras=False):
        police = QFont()
        police.setFamilies(["Cormorant Garamond", "Palatino Linotype", "Georgia"])
        police.setPixelSize(max(10, int(taille)))
        police.setBold(gras)
        police.setItalic(not gras)
        # Réduit la police avant de se résoudre à couper le texte.
        while (
            police.pixelSize() > 11
            and QFontMetricsF(police).horizontalAdvance(texte) > rect.width()
        ):
            police.setPixelSize(police.pixelSize() - 1)
        texte = QFontMetricsF(police).elidedText(
            texte, Qt.TextElideMode.ElideRight, rect.width()
        )
        painter.setFont(police)
        painter.setPen(couleur)
        painter.drawText(
            rect, Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, texte
        )
