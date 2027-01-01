################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_2_Mer                                         #
# 4.3.2.0 – Outils communs aux dessins marins                                  #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math
from functools import lru_cache

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QColor,
    QImage,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QRadialGradient,
)

# Tous les animaux sont décrits dans un repère où leur longueur vaut 1, tournés
# vers la droite, avec la lumière qui vient du haut.


# 1 -- Repère et couleurs ------------------------------------------------------


def preparer(
    painter: QPainter, centre: QPointF, taille: float, sens: float = 1.0
) -> None:
    """
    Place le repère d'un animal. À refermer par ``painter.restore()``.

    sens : 1 vers la droite, -1 vers la gauche.
    """

    painter.save()
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.translate(centre)
    painter.scale(taille * sens, taille)


def melanger(couleur_1: QColor | str, couleur_2: QColor | str, poids: float) -> QColor:
    """Mélange deux couleurs : 0 renvoie la première, 1 la seconde."""

    c1, c2 = QColor(couleur_1), QColor(couleur_2)
    return QColor(
        *(
            round(a + (b - a) * poids)
            for a, b in zip(c1.getRgb(), c2.getRgb(), strict=True)
        )
    )


def translucide(couleur: QColor | str, alpha: int) -> QColor:
    """Renvoie la couleur avec l'opacité demandée (0-255)."""

    couleur = QColor(couleur)
    couleur.setAlpha(alpha)
    return couleur


def degrade_haut_bas(haut: float, bas: float, *etapes) -> QLinearGradient:
    """Dégradé vertical défini par des couples (position, couleur)."""

    degrade = QLinearGradient(0, haut, 0, bas)
    for position, couleur in etapes:
        degrade.setColorAt(position, QColor(couleur))
    return degrade


def crayon(couleur: QColor | str, epaisseur: float) -> QPen:
    """Trait aux bouts et aux angles arrondis."""

    return QPen(
        QColor(couleur),
        epaisseur,
        Qt.PenStyle.SolidLine,
        Qt.PenCapStyle.RoundCap,
        Qt.PenJoinStyle.RoundJoin,
    )


# 2 -- Formes ------------------------------------------------------------------


def courbe(points: list, fermee: bool = False) -> QPainterPath:
    """Courbe souple passant par tous les points, donnés en couples (x, y)."""

    n = len(points)

    def point(i: int) -> tuple:
        return points[i % n] if fermee else points[max(0, min(n - 1, i))]

    chemin = QPainterPath(QPointF(*points[0]))

    for i in range(n if fermee else n - 1):
        (x0, y0), (x1, y1) = point(i - 1), point(i)
        (x2, y2), (x3, y3) = point(i + 1), point(i + 2)
        chemin.cubicTo(
            x1 + (x2 - x0) / 6,
            y1 + (y2 - y0) / 6,
            x2 - (x3 - x1) / 6,
            y2 - (y3 - y1) / 6,
            x2,
            y2,
        )

    if fermee:
        chemin.closeSubpath()

    return chemin


def nageoire(depart: tuple, *arcs) -> QPainterPath:
    """
    Forme fermée faite d'arcs successifs (point de contrôle, arrivée).

    Les angles entre deux arcs restent vifs : c'est ce qu'il faut pour la
    pointe d'un aileron ou d'une queue.
    """

    chemin = QPainterPath(QPointF(*depart))
    for controle, arrivee in arcs:
        chemin.quadTo(QPointF(*controle), QPointF(*arrivee))
    chemin.closeSubpath()

    return chemin


def ruban(points: list, largeurs: list) -> QPainterPath:
    """Bande souple centrée sur les points, de largeur variable."""

    gauche, droite = [], []

    for i, ((x, y), largeur) in enumerate(zip(points, largeurs, strict=True)):
        x0, y0 = points[max(0, i - 1)]
        x1, y1 = points[min(len(points) - 1, i + 1)]
        norme = math.hypot(x1 - x0, y1 - y0) or 1.0
        nx, ny = -(y1 - y0) / norme * largeur / 2, (x1 - x0) / norme * largeur / 2
        gauche.append((x + nx, y + ny))
        droite.append((x - nx, y - ny))

    return courbe(gauche + droite[::-1], fermee=True)


# 3 -- Œil ---------------------------------------------------------------------


def dessiner_oeil(
    painter: QPainter,
    x: float,
    y: float,
    rayon: float,
    fond: QColor | str = "#FFFFFF",
    regard: float = 0.22,
) -> None:
    """Dessine un œil avec son reflet. regard : décalage de la pupille."""

    painter.setPen(crayon(QColor(24, 30, 44, 150), rayon * 0.22))
    painter.setBrush(QColor(fond))
    painter.drawEllipse(QPointF(x, y), rayon, rayon)

    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor("#161B28"))
    painter.drawEllipse(QPointF(x + rayon * regard, y), rayon * 0.62, rayon * 0.62)

    painter.setBrush(QColor(255, 255, 255, 235))
    painter.drawEllipse(
        QPointF(x + rayon * (regard + 0.22), y - rayon * 0.26),
        rayon * 0.22,
        rayon * 0.22,
    )


# 4 -- Taches floues -----------------------------------------------------------


@lru_cache(maxsize=32)
def tache_floue(rgb: int, milieu: float) -> QImage:
    """
    Tache ronde aux bords fondus, à étirer sur la place voulue.

    milieu : opacité à mi-chemin du bord. L'image est gardée : la poser coûte bien
    moins cher que de remplir un dégradé à chaque fois.
    """

    cote = 32
    image = QImage(cote, cote, QImage.Format.Format_ARGB32_Premultiplied)
    image.fill(Qt.GlobalColor.transparent)
    degrade = QRadialGradient(cote / 2, cote / 2, cote / 2)
    for part, reste in ((0, 1), (0.5, milieu), (0.75, 0.38 * milieu), (1, 0)):
        degrade.setColorAt(part, translucide(QColor(rgb), round(255 * reste)))
    painter = QPainter(image)
    painter.fillRect(image.rect(), degrade)
    painter.end()
    return image


def poser_tache(
    painter: QPainter, image: QImage, centre: QPointF, rx: float, ry: float
) -> None:
    """Étire une tache floue autour de ce point."""

    painter.drawImage(
        QRectF(centre.x() - rx, centre.y() - ry, 2 * rx, 2 * ry),
        image,
        QRectF(image.rect()),
    )
