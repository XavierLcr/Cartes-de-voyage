################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_4                                #
# Onglet 4.4.10 – Outils de dessin communs à la scène                          #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QColor,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPolygonF,
    QRadialGradient,
)

# Polices des inscriptions, de la préférée à la plus courante
POLICES = ["Palatino Linotype", "Georgia", "Times New Roman"]


# 1 -- Couleurs ----------------------------------------------------------------


def melanger(
    couleur_1: QColor | str,
    couleur_2: QColor | str,
    poids: float,
) -> QColor:
    """Mélange deux couleurs : 0 renvoie la première, 1 la seconde."""

    c1, c2 = QColor(couleur_1), QColor(couleur_2)
    poids = max(0.0, min(1.0, poids))

    return QColor(
        *(
            round(a + (b - a) * poids)
            for a, b in zip(c1.getRgb(), c2.getRgb(), strict=True)
        )
    )


def degrade(debut: QPointF, fin: QPointF, *etapes) -> QLinearGradient:
    """Dégradé linéaire défini par des couples (position, couleur)."""

    resultat = QLinearGradient(debut, fin)

    for position, couleur in etapes:
        resultat.setColorAt(position, QColor(couleur))

    return resultat


def degrade_vertical(rect: QRectF, *etapes) -> QLinearGradient:
    """Dégradé du haut vers le bas du rectangle."""

    return degrade(rect.topLeft(), rect.bottomLeft(), *etapes)


def degrade_horizontal(rect: QRectF, *etapes) -> QLinearGradient:
    """Dégradé de la gauche vers la droite du rectangle."""

    return degrade(rect.topLeft(), rect.topRight(), *etapes)


# 2 -- Formes ------------------------------------------------------------------


def polygone(*points) -> QPolygonF:
    """Polygone défini par des couples (x, y)."""

    return QPolygonF([QPointF(x, y) for x, y in points])


def courbe(points: list, fermee: bool = False) -> QPainterPath:
    """Courbe souple passant près des points, donnés en couples (x, y)."""

    points = [QPointF(x, y) for x, y in points]

    if fermee:
        chemin = QPainterPath((points[-1] + points[0]) / 2)
        for point, suivant in zip(points, points[1:] + points[:1], strict=True):
            chemin.quadTo(point, (point + suivant) / 2)
        chemin.closeSubpath()
        return chemin

    chemin = QPainterPath(points[0])
    for point, suivant in zip(points[1:-1], points[2:], strict=True):
        chemin.quadTo(point, (point + suivant) / 2)
    chemin.lineTo(points[-1])

    return chemin


def vers_point_fuite(point: QPointF, fuite: QPointF, recul: float) -> QPointF:
    """Recule un point vers le point de fuite (0 = immobile, 1 = à l'infini)."""

    return point + (fuite - point) * recul


# 3 -- Ombres et lueurs --------------------------------------------------------


def dessiner_tache(
    painter: QPainter,
    centre: QPointF,
    rayon_x: float,
    rayon_y: float,
    couleur: QColor,
    coeur: float = 0.0,
) -> None:
    """
    Dessine une tache ovale aux bords fondus : ombre au sol ou lueur.

    coeur : part du rayon gardant la couleur pleine.
    """

    if rayon_x <= 0 or rayon_y <= 0:
        return

    transparente = QColor(couleur)
    transparente.setAlpha(0)
    moyenne = QColor(couleur)
    moyenne.setAlpha(round(couleur.alpha() * 0.45))

    fondu = QRadialGradient(QPointF(0, 0), rayon_x)
    fondu.setColorAt(0.0, couleur)
    fondu.setColorAt(coeur, couleur)
    fondu.setColorAt(coeur + (1 - coeur) * 0.5, moyenne)
    fondu.setColorAt(1.0, transparente)

    painter.save()
    painter.translate(centre)
    painter.scale(1.0, rayon_y / rayon_x)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(fondu)
    painter.drawEllipse(QPointF(0, 0), rayon_x, rayon_x)
    painter.restore()


# 4 -- Rameau de laurier -------------------------------------------------------


def dessiner_laurier(
    painter: QPainter,
    depart: QPointF,
    controle: QPointF,
    arrivee: QPointF,
    taille_feuille: float,
    couleur: QColor,
    n_paires: int = 5,
) -> None:
    """Dessine un rameau de laurier le long d'une courbe, feuilles par paires."""

    tige = QPainterPath(depart)
    tige.quadTo(controle, arrivee)

    ombre = melanger(couleur, "#2B1D0A", 0.38)
    lumiere = melanger(couleur, "#FFF6D8", 0.45)

    painter.save()
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(QPen(ombre, max(0.5, taille_feuille * 0.09)))
    painter.drawPath(tige)

    for i in range(n_paires + 1):
        t = 0.06 + 0.94 * i / n_paires
        echelle = taille_feuille * (1.0 - 0.35 * t)
        point = tige.pointAtPercent(t)
        angle = -tige.angleAtPercent(min(t, 0.999))
        bout = i == n_paires

        for cote in (0,) if bout else (-1, 1):
            painter.save()
            painter.translate(point)
            painter.rotate(angle + cote * 38)

            feuille = QPainterPath(QPointF(0, 0))
            feuille.quadTo(echelle * 0.45, -echelle * 0.36, echelle, 0)
            feuille.quadTo(echelle * 0.45, echelle * 0.36, 0, 0)

            painter.setPen(QPen(ombre, max(0.35, echelle * 0.05)))
            painter.setBrush(couleur if cote >= 0 else lumiere)
            painter.drawPath(feuille)
            painter.restore()

    painter.restore()
