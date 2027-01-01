################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_4_Transports                                  #
# 4.3.4.9 – Ballon                                                             #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QPointF, Qt
from PyQt6.QtGui import QColor, QPainter, QPainterPath, QRadialGradient

from _0_Utilitaires._0_02_couleurs import melanger
from _4_Interface._4_3_Dessins._4_3_0_outils import crayon, preparer

# Place du ballon autour de son centre, pour une hauteur de 1 : gauche, haut,
# droite et bas. Le fil part du bas du nœud, en (0, BAS_DU_NOEUD).
CADRE = (-0.44, -0.54, 0.44, 0.60)
BAS_DU_NOEUD = 0.56


# 1 -- Ballon ------------------------------------------------------------------


def _enveloppe() -> QPainterPath:
    """Contour du ballon, un peu resserré vers son nœud."""

    forme = QPainterPath(QPointF(0, -0.50))
    forme.cubicTo(0.27, -0.50, 0.40, -0.29, 0.40, -0.06)
    forme.cubicTo(0.40, 0.20, 0.18, 0.42, 0.035, 0.485)
    forme.lineTo(-0.035, 0.485)
    forme.cubicTo(-0.18, 0.42, -0.40, 0.20, -0.40, -0.06)
    forme.cubicTo(-0.40, -0.29, -0.27, -0.50, 0, -0.50)
    return forme


def dessiner_ballon(
    painter: QPainter, centre: QPointF, taille: float, couleur: QColor | str
) -> None:
    """Dessine un ballon de baudruche, sans son fil. taille : sa hauteur."""

    preparer(painter, centre, taille)
    enveloppe, sombre = _enveloppe(), melanger(couleur, "#1B2038", 0.30)

    noeud = QPainterPath(QPointF(0, 0.47))
    noeud.lineTo(0.075, BAS_DU_NOEUD)
    noeud.quadTo(0, BAS_DU_NOEUD - 0.03, -0.075, BAS_DU_NOEUD)
    noeud.closeSubpath()
    painter.setPen(Qt.PenStyle.NoPen)
    painter.fillPath(noeud, sombre)

    # -- Volume, éclairé par la gauche -------------------------------------------
    volume = QRadialGradient(QPointF(-0.04, -0.04), 0.60, QPointF(-0.17, -0.24))
    volume.setColorAt(0.0, melanger(couleur, "#FFFFFF", 0.42))
    volume.setColorAt(0.42, QColor(couleur))
    volume.setColorAt(1.0, sombre)
    painter.fillPath(enveloppe, volume)

    # -- Fenêtre reflétée, et lumière renvoyée par le bas ------------------------
    reflet = QPainterPath(QPointF(-0.25, -0.12))
    reflet.cubicTo(-0.27, -0.27, -0.19, -0.38, -0.09, -0.41)
    reflet.cubicTo(-0.15, -0.33, -0.18, -0.24, -0.17, -0.12)
    reflet.closeSubpath()
    painter.fillPath(reflet, QColor(255, 255, 255, 135))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(crayon(QColor(255, 255, 255, 50), 0.030))
    bord = QPainterPath(QPointF(0.32, 0.06))
    bord.quadTo(0.26, 0.24, 0.12, 0.35)
    painter.drawPath(bord)
    painter.restore()
