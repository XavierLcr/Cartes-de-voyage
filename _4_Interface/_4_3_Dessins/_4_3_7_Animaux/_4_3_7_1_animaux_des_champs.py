################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_7_Animaux                                     #
# 4.3.7.1 – Petits animaux des champs : renard, lapin, hérisson, canards       #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import math
from collections.abc import Callable

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPainterPath

from _4_Interface._4_3_Dessins._4_3_0_outils import courbe, crayon, preparer, ruban

# Les animaux sont décrits dans un repère où leur longueur vaut 1, posés sur
# le sol en y = 0 et tournés vers la droite. ``pas`` compte leurs foulées.


# 1 -- Outils ------------------------------------------------------------------


def _patte(
    painter: QPainter,
    haut: tuple,
    articulations: tuple,
    pas: float,
    sol: float,
    amplitude: float,
    couleurs: tuple,
) -> None:
    """
    Patte d'un animal qui trotte, de la cuisse ou de l'épaule jusqu'au pied.

    Le pied posé recule à la vitesse du sol, puis se lève et revient devant.

    haut : départ de la patte ;
    articulations : pour chacune, sa place entre le haut et le pied, son écart
    vers l'avant, l'écart ajouté quand la patte se lève, et la largeur ;
    amplitude : écart du pied vers l'avant, puis vers l'arrière ;
    couleurs : pelage et chaussette.
    """

    pas %= 1.0
    if pas < 0.5:
        ecart, leve = 1 - 4 * pas, 0.0
    else:
        retour = 2 * pas - 1
        ecart, leve = -math.cos(math.pi * retour), math.sin(math.pi * retour)
    x, y = haut
    pied = (x + amplitude * ecart, sol - 0.060 * leve)

    points, largeurs = [haut], [0.085]
    for part, avance, pli, largeur in articulations:
        points.append(
            (
                x + (pied[0] - x) * part + avance + pli * leve,
                y + (pied[1] - y) * part,
            )
        )
        largeurs.append(largeur)
    points.append((pied[0], pied[1] - 0.012))
    largeurs.append(0.028)

    pelage, chaussette = couleurs
    painter.fillPath(ruban(points, largeurs), pelage)
    painter.fillPath(ruban(points[-2:], largeurs[-2:]), chaussette)
    _rond(painter, *points[-2], largeurs[-2] / 2, largeurs[-2] / 2, chaussette)
    _rond(painter, pied[0] + 0.012, pied[1] - 0.013, 0.028, 0.014, chaussette)


def _rond(painter: QPainter, x: float, y: float, rx: float, ry: float, couleur) -> None:
    painter.setBrush(couleur)
    painter.drawEllipse(QPointF(x, y), rx, ry)


def _triangle(painter: QPainter, couleur, *points: tuple) -> None:
    """Dessine un triangle, pour une oreille ou un bec."""
    forme = QPainterPath(QPointF(*points[0]))
    for point in points[1:]:
        forme.lineTo(*point)
    forme.closeSubpath()
    painter.fillPath(forme, couleur)


# 2 -- Animaux -----------------------------------------------------------------


# Distance parcourue par le renard à chaque foulée, en parts de sa longueur
_FOULEE_RENARD = 0.52


def _dessiner_renard(painter: QPainter, pas: float, c: Callable) -> None:
    """Renard qui trotte, la queue à l'horizontale."""

    roux, sombre, clair = c("#E2752B"), c("#B4521C"), c("#FFF4E6")
    noir = c("#3A2A2A")
    tour = math.tau * pas
    saut = 0.008 * math.sin(2 * tour)
    painter.translate(0, saut)

    # Genou et jarret derrière, coude et poignet devant : les pattes en
    # diagonale avancent ensemble
    arriere = ((0.36, 0.030, 0.020, 0.066), (0.68, -0.040, -0.012, 0.034))
    avant = ((0.38, -0.014, 0.010, 0.052), (0.70, 0.004, 0.034, 0.034))

    def pattes(decalage: float, recul: float, couleurs: tuple) -> None:
        """Patte arrière et patte avant d'un même côté."""

        for x, articulations, phase in ((-0.105, arriere, 0.0), (0.175, avant, 0.5)):
            _patte(
                painter,
                (x + recul, -0.255),
                articulations,
                pas + phase + decalage,
                -saut,
                _FOULEE_RENARD / 4,
                couleurs,
            )

    pattes(0.5, 0.022, (c("#96441A"), c("#2C1F21")))

    # Queue touffue, au bout blanc
    bat = 0.020 * math.sin(tour)
    queue = [(-0.13, -0.32), (-0.26, -0.30), (-0.40, -0.25 + bat), (-0.54, -0.27 + bat)]
    painter.fillPath(ruban(queue, [0.05, 0.115, 0.135, 0.03]), sombre)
    painter.fillPath(
        ruban([(x, y - 0.012) for x, y in queue], [0.04, 0.09, 0.10, 0.02]), roux
    )
    painter.fillPath(ruban([(x, y) for x, y in queue[2:]], [0.105, 0.025]), clair)

    # Corps, poitrail et tête
    painter.fillPath(
        ruban(
            [(-0.17, -0.305), (-0.05, -0.300), (0.10, -0.300), (0.23, -0.345)],
            [0.10, 0.165, 0.165, 0.10],
        ),
        roux,
    )
    painter.fillPath(
        courbe([(0.10, -0.235), (0.21, -0.27), (0.265, -0.36), (0.20, -0.235)], True),
        clair,
    )
    painter.fillPath(
        ruban([(0.17, -0.33), (0.24, -0.385), (0.30, -0.415)], [0.13, 0.11, 0.10]), roux
    )
    _triangle(painter, sombre, (0.235, -0.44), (0.245, -0.545), (0.295, -0.455))
    _rond(painter, 0.305, -0.420, 0.072, 0.060, roux)
    _triangle(painter, roux, (0.270, -0.45), (0.300, -0.560), (0.335, -0.450))
    _triangle(painter, noir, (0.288, -0.512), (0.300, -0.560), (0.314, -0.512))
    painter.fillPath(
        courbe([(0.33, -0.455), (0.46, -0.392), (0.34, -0.368)], True), roux
    )
    painter.fillPath(
        courbe([(0.29, -0.385), (0.36, -0.392), (0.45, -0.390), (0.35, -0.362)], True),
        clair,
    )
    _rond(painter, 0.452, -0.395, 0.014, 0.012, noir)
    _rond(painter, 0.335, -0.425, 0.011, 0.013, noir)

    pattes(0.0, 0.0, (roux, noir))
    _rond(painter, -0.100, -0.285, 0.072, 0.080, roux)


def _dessiner_lapin(painter: QPainter, pas: float, c: Callable) -> None:
    """Lapin qui avance par bonds."""

    gris, sombre, clair = c("#B99C82"), c("#92765E"), c("#FFFFFF")

    # Un bond occupe les deux tiers de la foulée, puis le lapin se ramasse
    t = min(1.0, (pas % 1.0) / 0.66)
    elan = math.sin(math.pi * t)
    painter.translate(0, -0.24 * elan)
    painter.rotate(-13 * math.sin(math.tau * t))

    for ecart, couleur in ((0.05, sombre), (0.0, gris)):
        arriere = [
            (-0.20, -0.17),
            (-0.24 - 0.12 * elan, -0.06),
            (-0.10 - 0.36 * elan, -0.02 + 0.03 * elan),
        ]
        avant = [
            (0.18, -0.16),
            (0.21 + 0.06 * elan, -0.07),
            (0.24 + 0.15 * elan, -0.02 - 0.03 * elan),
        ]
        for points, largeurs in (
            (arriere, (0.13, 0.085, 0.05)),
            (avant, (0.08, 0.055, 0.045)),
        ):
            painter.fillPath(
                ruban([(x + ecart, y) for x, y in points], list(largeurs)), couleur
            )

    _rond(painter, -0.375, -0.255, 0.070, 0.066, clair)
    painter.fillPath(
        courbe(
            [
                (-0.36, -0.21),
                (-0.27, -0.375),
                (-0.04, -0.395),
                (0.21, -0.31),
                (0.23, -0.17),
                (-0.04, -0.105),
                (-0.27, -0.105),
            ],
            True,
        ),
        gris,
    )
    _rond(painter, -0.215, -0.215, 0.125, 0.120, sombre)
    _rond(painter, -0.228, -0.228, 0.118, 0.112, gris)
    _rond(painter, 0.17, -0.185, 0.075, 0.062, clair)

    # Oreilles, couchées pendant le bond, puis tête
    for ecart, couleur in ((0.030, sombre), (0.0, gris)):
        bout = (0.215 - 0.14 * elan + ecart, -0.70 + 0.10 * elan)
        painter.fillPath(
            ruban(
                [(0.265 + ecart, -0.42), ((0.265 + bout[0]) / 2 + ecart, -0.57), bout],
                [0.055, 0.082, 0.025],
            ),
            couleur,
        )
    _rond(painter, 0.300, -0.365, 0.128, 0.105, gris)
    _rond(painter, 0.375, -0.332, 0.060, 0.048, clair)
    _rond(painter, 0.425, -0.360, 0.018, 0.015, c("#D98A8A"))
    _rond(painter, 0.325, -0.388, 0.020, 0.023, c("#2B2228"))
    _rond(painter, 0.331, -0.396, 0.007, 0.007, c("#FFFFFF"))


def _dessiner_herisson(painter: QPainter, pas: float, c: Callable) -> None:
    """Hérisson qui trottine, le nez en avant."""

    beige, brun, sombre = c("#F7E6CC"), c("#7A5B46"), c("#4C382E")
    painter.translate(0, 0.010 * math.sin(2 * math.tau * pas))

    for x, decalage in ((-0.24, 0.0), (-0.12, math.pi), (0.12, 0.6), (0.24, 3.7)):
        ecart = 0.045 * math.sin(math.tau * pas + decalage)
        painter.setPen(crayon(c("#B98F6A"), 0.070))
        painter.drawLine(QPointF(x, -0.09), QPointF(x + ecart, -0.032))
    painter.setPen(Qt.PenStyle.NoPen)

    # Tête pointue, puis manteau de piquants
    painter.fillPath(
        courbe(
            [
                (0.12, -0.33),
                (0.30, -0.29),
                (0.49, -0.165),
                (0.33, -0.085),
                (0.05, -0.07),
            ],
            True,
        ),
        beige,
    )
    contour = QPainterPath(QPointF(-0.44, -0.10))
    n = 17
    for i in range(n + 1):
        angle = math.pi * (1 - i / n)
        for rayon, demi in ((1.0, 0.0), (1.17, 0.5)):
            if i == n and demi:
                continue
            a = angle - demi * math.pi / n
            contour.lineTo(
                -0.075 + 0.355 * rayon * math.cos(a),
                -0.10 - 0.340 * rayon * math.sin(a),
            )
    contour.quadTo(-0.05, -0.030, -0.44, -0.10)
    painter.fillPath(contour, sombre)
    _rond(painter, -0.085, -0.225, 0.300, 0.185, brun)
    painter.setPen(crayon(c("#C6A27C"), 0.020))
    for x, y in (
        (-0.30, -0.22),
        (-0.22, -0.32),
        (-0.12, -0.25),
        (-0.06, -0.36),
        (0.03, -0.28),
        (0.11, -0.34),
        (0.13, -0.21),
        (-0.20, -0.17),
        (-0.03, -0.17),
    ):
        painter.drawLine(QPointF(x, y), QPointF(x - 0.040, y - 0.045))
    painter.setPen(Qt.PenStyle.NoPen)

    _rond(painter, 0.225, -0.285, 0.044, 0.046, c("#C99F78"))
    _rond(painter, 0.485, -0.170, 0.032, 0.028, c("#2B2228"))
    _rond(painter, 0.335, -0.220, 0.022, 0.026, c("#2B2228"))
    _rond(painter, 0.342, -0.229, 0.007, 0.007, c("#FFFFFF"))


def _dessiner_canard(
    painter: QPainter, pas: float, corps, aile, tete, bec, pattes, oeil
) -> None:
    """Canard qui se dandine, dans un repère où il mesure 1."""

    tour = math.tau * pas
    painter.save()
    for decalage in (0.0, math.pi):
        ecart = 0.12 * math.sin(tour + decalage)
        painter.setPen(crayon(pattes, 0.055))
        painter.drawLine(QPointF(-0.02, -0.22), QPointF(-0.02 + ecart, -0.03))
        painter.drawLine(QPointF(-0.02 + ecart, -0.025), QPointF(0.07 + ecart, -0.025))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.rotate(3.5 * math.sin(tour))

    painter.fillPath(
        courbe(
            [
                (-0.52, -0.50),
                (-0.30, -0.45),
                (0.05, -0.52),
                (0.28, -0.42),
                (0.20, -0.20),
                (-0.10, -0.14),
                (-0.36, -0.24),
            ],
            True,
        ),
        corps,
    )
    painter.fillPath(
        courbe(
            [
                (-0.36, -0.42),
                (-0.10, -0.46),
                (0.12, -0.38),
                (-0.06, -0.25),
                (-0.28, -0.29),
            ],
            True,
        ),
        aile,
    )
    painter.fillPath(
        ruban([(0.17, -0.38), (0.25, -0.54), (0.27, -0.70)], [0.20, 0.13, 0.15]), corps
    )
    _rond(painter, 0.285, -0.755, 0.120, 0.108, tete)
    painter.fillPath(courbe([(0.38, -0.80), (0.54, -0.735), (0.38, -0.700)], True), bec)
    _rond(painter, 0.320, -0.785, 0.021, 0.023, oeil)
    painter.restore()


def _dessiner_cane(painter: QPainter, pas: float, c: Callable) -> None:
    """Une cane blanche, suivie de ses trois canetons."""

    bec, oeil = c("#F39A2B"), c("#2B2228")
    for i in range(3):
        painter.save()
        painter.translate(-0.10 - 0.175 * i, 0)
        painter.scale(0.165, 0.165)
        _dessiner_canard(
            painter,
            2 * pas + 0.3 * i,
            c("#FFD94F"),
            c("#F2BE2E"),
            c("#FFE27A"),
            bec,
            bec,
            oeil,
        )
        painter.restore()
    painter.translate(0.27, 0)
    painter.scale(0.40, 0.40)
    _dessiner_canard(
        painter, pas, c("#FFFFFF"), c("#DCE4F0"), c("#FFFFFF"), bec, bec, oeil
    )


# 3 -- Dessin d'un animal ------------------------------------------------------


# Dessin, longueur par rapport au renard, et foulée en parts de sa longueur
ANIMAUX = {
    "renard": (_dessiner_renard, 1.00, _FOULEE_RENARD),
    "lapin": (_dessiner_lapin, 0.50, 1.55),
    "herisson": (_dessiner_herisson, 0.42, 0.55),
    "cane": (_dessiner_cane, 1.15, 0.24),
}


def dessiner_animal(
    painter: QPainter,
    nom: str,
    pied: QPointF,
    taille: float,
    chemin: float,
    sens: float = 1.0,
    eclairer: Callable = QColor,
) -> None:
    """
    Dessine un animal qui marche.

    nom : clé de ``ANIMAUX`` ;
    taille : longueur d'un renard, dont dépend celle des autres ;
    chemin : distance déjà parcourue, dans la même unité, dont se déduit la
    position des pattes ;
    sens : 1 vers la droite, -1 vers la gauche.
    """

    dessin, longueur, foulee = ANIMAUX[nom]
    taille *= longueur

    painter.save()
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(12, 24, 48, 44))
    painter.drawEllipse(
        QRectF(
            pied.x() - taille * 0.42,
            pied.y() - taille * 0.035,
            taille * 0.84,
            taille * 0.07,
        )
    )
    painter.restore()

    preparer(painter, pied, taille, sens)
    painter.setPen(Qt.PenStyle.NoPen)
    dessin(painter, chemin / (taille * foulee), eclairer)
    painter.restore()
