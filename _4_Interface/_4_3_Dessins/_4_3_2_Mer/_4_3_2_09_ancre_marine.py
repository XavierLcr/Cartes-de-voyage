################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_2_Mer                                         #
# 4.3.2.9 – Ancre marine                                                       #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QPointF, Qt
from PyQt6.QtGui import QColor, QPainter, QPainterPath

from _0_Utilitaires._0_02_couleurs import melanger
from _4_Interface._4_3_Dessins._4_3_0_outils import courbe, crayon, nageoire, preparer


# 1 -- Fonction de création de l'ancre -----------------------------------------


def _dessiner_ancre(
    painter: QPainter,
    centre: QPointF,
    taille: float,
    inclinaison: float = 0.0,
    couleur: QColor | str | None = None,
) -> None:
    """
    Dessine une vieille ancre et son bout de corde, de hauteur ``taille``.

    inclinaison : en degrés, positive vers la droite.
    """

    couleur = QColor(couleur) if couleur else QColor("#5C6878")
    contour = melanger(couleur, "#151A24", 0.65)
    clair = melanger(couleur, "#FFFFFF", 0.42)

    preparer(painter, centre, taille)
    painter.rotate(inclinaison)
    painter.setBrush(Qt.BrushStyle.NoBrush)

    # Bras en arc de cercle, puis verge et jas : un trait sombre dessous,
    # la couleur dessus et un filet de lumière à gauche
    arc = QPainterPath(QPointF(-0.345, 0.140))
    arc.cubicTo(-0.270, 0.440, 0.270, 0.440, 0.345, 0.140)
    verge = QPainterPath(QPointF(0, -0.330))
    verge.lineTo(0, 0.350)
    jas = QPainterPath(QPointF(-0.215, -0.235))
    jas.lineTo(0.215, -0.235)

    for teinte, marge in ((contour, 0.042), (couleur, 0.0)):
        for chemin, epaisseur in ((arc, 0.082), (verge, 0.080), (jas, 0.056)):
            painter.setPen(crayon(teinte, epaisseur + marge))
            painter.drawPath(chemin)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(teinte)
        for x in (-0.225, 0.225):
            r = 0.045 + marge / 2
            painter.drawEllipse(QPointF(x, -0.235), r, r)
        painter.setBrush(Qt.BrushStyle.NoBrush)

    painter.setPen(crayon(clair, 0.016))
    painter.drawLine(QPointF(-0.018, -0.300), QPointF(-0.018, 0.310))
    painter.drawLine(QPointF(-0.200, -0.250), QPointF(0.200, -0.250))

    # Pattes pointues au bout des bras
    painter.setPen(crayon(contour, 0.022))
    painter.setBrush(couleur)
    for cote in (-1, 1):
        painter.drawPath(
            nageoire(
                (cote * 0.395, 0.030),
                ((cote * 0.470, 0.130), (cote * 0.455, 0.235)),
                ((cote * 0.350, 0.235), (cote * 0.250, 0.165)),
                ((cote * 0.340, 0.110), (cote * 0.395, 0.030)),
            )
        )

    # Anneau
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(crayon(contour, 0.076))
    painter.drawEllipse(QPointF(0, -0.415), 0.072, 0.072)
    painter.setPen(crayon(couleur, 0.036))
    painter.drawEllipse(QPointF(0, -0.415), 0.072, 0.072)

    # Corde nouée à l'anneau, qui s'enroule autour de la verge
    corde = courbe(
        [
            (0.045, -0.470),
            (0.120, -0.360),
            (0.040, -0.150),
            (-0.075, -0.050),
            (0.075, 0.060),
            (0.180, 0.110),
            (0.225, 0.270),
        ]
    )
    painter.setPen(crayon("#6B4A25", 0.066))
    painter.drawPath(corde)
    painter.setPen(crayon("#D9B679", 0.040))
    painter.drawPath(corde)

    painter.restore()
