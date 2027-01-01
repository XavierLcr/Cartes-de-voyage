################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins                                                    #
# 4.3.0 – Outils communs à tous les dessins                                    #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math
from functools import lru_cache

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QBrush,
    QColor,
    QGradient,
    QImage,
    QPainter,
    QPainterPath,
    QPen,
    QPolygonF,
    QRadialGradient,
)

from _0_Utilitaires._0_02_couleurs import avec_alpha

# Ce qui remplit une forme
Pinceau = QBrush | QGradient | QColor | str


# 1 -- Repère ------------------------------------------------------------------


def preparer(
    painter: QPainter, centre: QPointF, taille: float, sens: float = 1.0
) -> None:
    """
    Place un repère où le dessin a une longueur de 1, tourné vers la droite.

    À refermer par ``painter.restore()``.

    sens : 1 vers la droite, -1 vers la gauche.
    """

    painter.save()
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.translate(centre)
    painter.scale(taille * sens, taille)


# 2 -- Contours ----------------------------------------------------------------


def polygone(*points) -> QPolygonF:
    """Polygone défini par des couples (x, y)."""

    return QPolygonF([QPointF(x, y) for x, y in points])


def contour(depart: tuple, *etapes: tuple, ferme: bool = True) -> QPainterPath:
    """
    Trace un contour. Chaque étape contient deux nombres (segment droit), quatre
    (courbe à un point de contrôle) ou six (courbe à deux points de contrôle).
    """

    chemin = QPainterPath(QPointF(*depart))
    for etape in etapes:
        {2: chemin.lineTo, 4: chemin.quadTo, 6: chemin.cubicTo}[len(etape)](*etape)
    if ferme:
        chemin.closeSubpath()
    return chemin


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


# 3 -- Traits et surfaces ------------------------------------------------------


def crayon(couleur: QColor | str, epaisseur: float) -> QPen:
    """Trait aux bouts et aux angles arrondis."""

    return QPen(
        QColor(couleur),
        epaisseur,
        Qt.PenStyle.SolidLine,
        Qt.PenCapStyle.RoundCap,
        Qt.PenJoinStyle.RoundJoin,
    )


def trait(
    painter: QPainter, couleur: QColor | str, epaisseur: float, *points: tuple
) -> None:
    """Trace une ligne brisée aux extrémités rondes."""

    painter.setPen(crayon(couleur, epaisseur))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawPolyline(polygone(*points))


def _remplir(painter: QPainter, pinceau: Pinceau) -> None:
    """Prépare le remplissage d'une forme sans bordure."""

    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(pinceau) if isinstance(pinceau, str) else pinceau)


def bloc(
    painter: QPainter,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    pinceau: Pinceau,
    rayon: float = 0.0,
) -> None:
    """Remplit un rectangle, donné par ses bords, aux coins arrondis."""

    _remplir(painter, pinceau)
    painter.drawRoundedRect(QRectF(x1, y1, x2 - x1, y2 - y1), rayon, rayon)


def facette(painter: QPainter, pinceau: Pinceau, *points: tuple) -> None:
    """Remplit un polygone."""

    _remplir(painter, pinceau)
    painter.drawPolygon(polygone(*points))


def disque(
    painter: QPainter,
    pinceau: Pinceau,
    x: float,
    y: float,
    rx: float,
    ry: float | None = None,
) -> None:
    """Remplit un disque ou une ellipse."""

    _remplir(painter, pinceau)
    painter.drawEllipse(QPointF(x, y), rx, rx if ry is None else ry)


def halo(
    painter: QPainter, couleur: QColor | str, x: float, y: float, rayon: float, a: int
) -> None:
    """Lueur ronde d'opacité `a`, qui s'estompe vers les bords."""

    degrade = QRadialGradient(QPointF(x, y), rayon)
    degrade.setColorAt(0.0, avec_alpha(couleur, a))
    degrade.setColorAt(1.0, avec_alpha(couleur, 0))
    disque(painter, degrade, x, y, rayon)


# 4 -- Œil ---------------------------------------------------------------------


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


# 5 -- Taches floues -----------------------------------------------------------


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
        degrade.setColorAt(part, avec_alpha(QColor(rgb), round(255 * reste)))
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
