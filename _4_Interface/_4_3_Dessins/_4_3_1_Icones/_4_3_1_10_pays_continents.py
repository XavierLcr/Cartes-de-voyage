################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_1_Icones                                      #
# 4.3.1.10 – Script de création de l'icône des pays visités par continent      #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QPointF, Qt
from PyQt6.QtGui import (
    QBrush,
    QColor,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPolygonF,
    QRadialGradient,
)


# 1 -- Données de la carte miniature -------------------------------------------


# Couleurs des continents dans l'onglet 4.1, assombries pour un fond clair
_COULEURS = {
    "Europe": "#9A0EE6",
    "Afrique": "#D4C220",
    "Asie": "#EE211E",
}

# Silhouettes simplifiées (longitude, latitude), tirées de la carte de l'onglet :
# l'icône ne fait que 35 pixels
_SILHOUETTES = {
    "Europe": (
        "-10,52 -4,59 1,53 8,56 5,62 17,69 29,71 31,63 28,57 40,49 34,45 42,41 36,36 "
        "23,37 16,38 9,44 -6,36 -9,37 -9,43 -3,46"
    ),
    "Afrique": (
        "-17,21 -6,35 9,37 17,31 22,33 34,31 43,12 51,12 39,-4 41,-16 36,-19 35,-24 "
        "28,-33 18,-34 12,-18 14,-10 9,4 -7,4 -17,13"
    ),
    "Asie": (
        "28,57 31,70 50,68 69,74 105,78 142,75 180,69 179,62 157,51 142,59 141,55 "
        "146,43 130,35 121,37 122,28 108,20 109,12 104,1 98,8 98,14 91,22 82,17 78,8 "
        "72,20 60,25 54,17 43,13 34,31 36,36 42,41 38,49"
    ),
}

# Un point par continent (longitude, latitude)
_POINTS = {
    "Europe": (13, 49),
    "Afrique": (20, 6),
    "Asie": (96, 38),
}

_ARETES = [
    ("Europe", "Afrique"),
    ("Europe", "Asie"),
    ("Afrique", "Asie"),
]


# 2 -- Fonction de création de l'icône -----------------------------------------


def _dessiner_icone_pays_continents(
    painter: QPainter, centre: QPointF, taille: float
) -> None:
    """Icône de l'onglet 4.1 : globe miniature où l'Europe, l'Afrique et l'Asie
    portent chacune un point à leur couleur, relié aux deux autres."""

    rayon_disque = taille * 0.475
    rayon_point = taille * 0.08

    def position(longitude: float, latitude: float) -> QPointF:
        # Longitudes resserrées pour que les trois continents tiennent dans le disque
        return QPointF(
            centre.x() + (longitude - 49) * taille * 0.0061,
            centre.y() - (latitude - 20) * taille * 0.0077,
        )

    painter.save()

    # -- Océan -------------------------------------------------------------------

    disque = QPainterPath()
    disque.addEllipse(centre, rayon_disque, rayon_disque)

    ocean = QRadialGradient(
        centre - QPointF(taille * 0.15, taille * 0.18), taille * 0.75
    )
    ocean.setColorAt(0.0, QColor("#F6FBFE"))
    ocean.setColorAt(1.0, QColor("#BFD9EB"))

    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QBrush(ocean))
    painter.drawPath(disque)

    # -- Continents --------------------------------------------------------------

    painter.setClipPath(disque)

    for continent, contour in _SILHOUETTES.items():
        couleur = QColor(_COULEURS[continent])
        couleur.setAlpha(125)
        painter.setBrush(QBrush(couleur))
        painter.drawPolygon(
            QPolygonF(
                [position(*map(float, point.split(","))) for point in contour.split()]
            )
        )

    painter.setClipping(False)

    # -- Bord du disque ----------------------------------------------------------

    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(QPen(QColor("#7FA6C2"), taille * 0.022))
    painter.drawPath(disque)

    # -- Arêtes ------------------------------------------------------------------

    for depart, arrivee in _ARETES:
        p1, p2 = position(*_POINTS[depart]), position(*_POINTS[arrivee])

        degrade = QLinearGradient(p1, p2)
        degrade.setColorAt(0.0, QColor(_COULEURS[depart]))
        degrade.setColorAt(1.0, QColor(_COULEURS[arrivee]))

        painter.setPen(
            QPen(
                QBrush(degrade),
                taille * 0.04,
                Qt.PenStyle.SolidLine,
                Qt.PenCapStyle.RoundCap,
            )
        )
        painter.drawLine(p1, p2)

    # -- Points ------------------------------------------------------------------

    for continent, coordonnees in _POINTS.items():
        point = position(*coordonnees)
        couleur = QColor(_COULEURS[continent])

        volume = QRadialGradient(
            point - QPointF(rayon_point * 0.3, rayon_point * 0.3), rayon_point * 1.3
        )
        volume.setColorAt(0.0, couleur.lighter(145))
        volume.setColorAt(1.0, couleur)

        painter.setPen(QPen(QColor("#FFFFFF"), taille * 0.022))
        painter.setBrush(QBrush(volume))
        painter.drawEllipse(point, rayon_point, rayon_point)

    painter.restore()
