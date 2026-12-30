################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_2_Mer                                         #
# 4.3.2.2 – Script de création de coquillages                                  #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math

from PyQt6.QtCore import QPointF, Qt
from PyQt6.QtGui import QColor, QPainter, QPainterPath, QRadialGradient, QTransform

from _4_Interface._4_3_Dessins._4_3_2_Mer._4_3_2_00_outils import (
    crayon,
    degrade_haut_bas,
    melanger,
    nageoire,
    preparer,
    translucide,
)


# 1 -- Coquille Saint-Jacques --------------------------------------------------


def _dessiner_saint_jacques(painter: QPainter, couleur: QColor, contour: QColor):
    """Éventail aux côtes arrondies, avec ses deux oreilles à la charnière."""

    # Charnière en bas, éventail ouvert vers le haut
    pied = QPointF(0.0, 0.40)
    n_cotes, ouverture = 9, math.radians(66)
    angles = [
        -math.pi / 2 - ouverture + 2 * ouverture * i / n_cotes
        for i in range(n_cotes + 1)
    ]

    def bord(angle: float, rayon: float = 1.0) -> QPointF:
        # Les côtés sont un peu plus courts que le milieu
        r = rayon * (0.80 - 0.10 * abs(math.cos(angle)))
        return pied + QPointF(r * 0.72 * math.cos(angle), r * math.sin(angle))

    # Oreilles
    painter.setPen(crayon(contour, 0.026))
    painter.setBrush(melanger(couleur, "#FFFFFF", 0.25))
    painter.drawPath(
        nageoire(
            (-0.20, 0.27),
            ((-0.21, 0.36), (-0.17, 0.43)),
            ((0.0, 0.46), (0.17, 0.43)),
            ((0.21, 0.36), (0.20, 0.27)),
        )
    )

    forme = QPainterPath(pied)
    forme.quadTo(QPointF(-0.17, 0.30), bord(angles[0]))
    for a, b in zip(angles, angles[1:]):
        forme.quadTo(bord((a + b) / 2, 1.13), bord(b))
    forme.quadTo(QPointF(0.17, 0.30), pied)
    forme.closeSubpath()

    volume = QRadialGradient(pied, 0.84)
    volume.setColorAt(0.0, melanger(couleur, "#7A2E2A", 0.30))
    volume.setColorAt(0.40, couleur)
    volume.setColorAt(0.80, melanger(couleur, "#FFFFFF", 0.55))
    volume.setColorAt(1.0, melanger(couleur, "#FFFFFF", 0.25))
    painter.setBrush(volume)
    painter.drawPath(forme)

    painter.save()
    painter.setClipPath(forme, Qt.ClipOperation.IntersectClip)

    # Stries de croissance
    painter.setBrush(Qt.BrushStyle.NoBrush)
    for rayon, alpha in ((0.42, 70), (0.60, 80), (0.77, 95)):
        painter.setPen(
            crayon(translucide(melanger(couleur, "#8E3B34", 0.6), alpha), 0.05)
        )
        strie = QPainterPath(bord(angles[0], rayon))
        for a, b in zip(angles, angles[1:]):
            strie.quadTo(bord((a + b) / 2, rayon * 1.13), bord(b, rayon))
        painter.drawPath(strie)

    # Côtes : un creux sombre, une arête claire
    for a, b in zip(angles, angles[1:]):
        milieu = (a + b) / 2
        painter.setPen(crayon(QColor(255, 255, 255, 120), 0.022))
        painter.drawLine(pied, bord(milieu, 1.0))
    for angle in angles[1:-1]:
        painter.setPen(crayon(translucide(contour, 150), 0.018))
        painter.drawLine(pied, bord(angle, 1.0))
    painter.restore()

    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(crayon(contour, 0.026))
    painter.drawPath(forme)


# 2 -- Coquillage en vis -------------------------------------------------------


def _rond(y: float, rayon: float, angles: tuple) -> QPainterPath:
    """Cercle centré en (0, y), fait d'un arc entre chaque angle et le suivant."""

    def bord(angle: float) -> QPointF:
        return QPointF(rayon * math.cos(angle), y + rayon * math.sin(angle))

    etapes = [math.radians(angle) for angle in angles]
    chemin = QPainterPath(bord(etapes[0]))
    for a, b in zip(etapes, etapes[1:]):
        # Longueur des poignées pour laquelle la courbe suit le cercle
        k = 4 / 3 * math.tan((b - a) / 4) * rayon
        depart, arrivee = bord(a), bord(b)
        chemin.cubicTo(
            depart + QPointF(-math.sin(a), math.cos(a)) * k,
            arrivee - QPointF(-math.sin(b), math.cos(b)) * k,
            arrivee,
        )

    return chemin


def _pivoter(profil: QPainterPath, face: QPainterPath, cap: float) -> QPainterPath:
    """Contour vu sous l'angle ``cap``, entre son profil (0) et sa face (pi / 2)."""

    c, s = math.cos(cap), math.sin(cap)
    chemin = QPainterPath(profil)
    for i in range(profil.elementCount()):
        a, b = profil.elementAt(i), face.elementAt(i)
        chemin.setElementPositionAt(i, c * a.x + s * b.x, (1 - s) * a.y + s * b.y)

    return chemin


def _dessiner_vis(
    painter: QPainter, couleur: QColor, contour: QColor, cap: float = 0.0
) -> None:
    """
    Cône torsadé couché sur le sable.

    cap : 0 pour l'ouverture à gauche, pi / 2 face à nous, pi à droite.
    """

    if cap > math.pi / 2:
        # De face, la coquille est symétrique : le passage ne se voit pas
        painter.save()
        painter.scale(-1, 1)
        _dessiner_vis(painter, couleur, contour, math.pi - cap)
        painter.restore()
        return

    # Tours de spire, du plus grand au plus petit
    x, demi = -0.18, 0.235
    tours = []
    for _ in range(7):
        largeur = demi * 0.70
        tours.append((x, demi, largeur))
        x += largeur * 0.98
        demi *= 0.735

    # Pointe d'abord : chaque tour recouvre le suivant
    for i, (x, demi, largeur) in reversed(list(enumerate(tours))):
        tour = QPainterPath(QPointF(x, -demi))
        tour.cubicTo(
            x + largeur * 1.05,
            -demi * 0.98,
            x + largeur * 1.55,
            demi * 0.30,
            x + largeur * 0.70,
            demi * 0.86,
        )
        tour.quadTo(x - largeur * 0.10, demi * 1.10, x - largeur * 0.30, demi * 0.80)
        tour.quadTo(x - largeur * 0.60, -demi * 0.40, x, -demi)
        tour.closeSubpath()
        # De face, la pointe est derrière l'ouverture, un peu plus haut
        recul = -0.35 * (x + 0.18)
        if cap:
            tour = _pivoter(tour, _rond(recul, demi, (-90, 50, 130, 270)), cap)
        milieu = recul * math.sin(cap)
        painter.setPen(crayon(contour, 0.022))
        painter.setBrush(
            degrade_haut_bas(
                milieu - demi,
                milieu + demi,
                (0.0, melanger(couleur, "#FFFFFF", 0.62)),
                (0.5, couleur),
                (1.0, melanger(couleur, "#6A2B22", 0.38)),
            )
        )
        painter.drawPath(tour)
        if i < 5:
            bande = QPainterPath(QPointF(x + largeur * 0.42, -demi * 0.72))
            bande.quadTo(x + largeur * 0.85, 0, x + largeur * 0.36, demi * 0.76)
            # Les bandes s'effacent quand la coquille se tourne vers nous
            bande = QTransform.fromScale(math.cos(cap), 1).map(bande)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            alpha = round(150 * math.cos(cap))
            painter.setPen(
                crayon(translucide(melanger(couleur, "#7A2E1E", 0.65), alpha), 0.030)
            )
            painter.drawPath(bande)

    # Ouverture nacrée
    painter.setPen(crayon(contour, 0.022))
    painter.setBrush(melanger(couleur, "#FFFFFF", 0.35))
    painter.drawPath(
        _pivoter(
            nageoire(
                (-0.13, -0.215),
                ((-0.42, -0.19), (-0.47, 0.060)),
                ((-0.43, 0.245), (-0.20, 0.215)),
                ((-0.06, 0.02), (-0.13, -0.215)),
            ),
            _rond(0.0, 0.205, (-90, -190, -290, -450)),
            cap,
        )
    )
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(melanger(couleur, "#5A2030", 0.55))
    painter.drawPath(
        _pivoter(
            nageoire(
                (-0.185, -0.130),
                ((-0.36, -0.10), (-0.385, 0.060)),
                ((-0.36, 0.165), (-0.225, 0.140)),
                ((-0.13, 0.02), (-0.185, -0.130)),
            ),
            _rond(0.0, 0.145, (-90, -190, -290, -450)),
            cap,
        )
    )


# 3 -- Fonction de création d'un coquillage ------------------------------------


def _dessiner_coquillage(
    painter: QPainter,
    centre: QPointF,
    taille: float,
    couleur: QColor | str = "#F2B49C",
    angle_deg: float = 0.0,
    forme: str = "saint-jacques",
) -> None:
    """
    Dessine un coquillage posé sur le sable, de longueur ``taille``.

    forme : 'saint-jacques' ou 'vis'.
    """

    couleur = QColor(couleur)
    contour = melanger(couleur, "#4A1E1A", 0.60)

    preparer(painter, centre, taille)

    # Ombre sur le sable
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(70, 40, 20, 60))
    if forme == "vis":
        painter.save()
        painter.rotate(angle_deg)
        painter.drawEllipse(QPointF(0.02, 0.17), 0.44, 0.13)
        painter.restore()
    else:
        painter.drawEllipse(QPointF(0.03, 0.36), 0.42, 0.14)

    painter.rotate(angle_deg)
    if forme == "vis":
        _dessiner_vis(painter, couleur, contour)
    else:
        _dessiner_saint_jacques(painter, couleur, contour)

    painter.restore()
