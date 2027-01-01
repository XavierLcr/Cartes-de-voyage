################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_4_Transports                                  #
# 4.3.4.8 – Cerf-volant                                                        #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math

from PyQt6.QtCore import QPointF, Qt
from PyQt6.QtGui import QColor, QPainter, QPainterPath

from _0_Utilitaires._0_02_couleurs import melanger
from _4_Interface._4_3_Dessins._4_3_0_outils import courbe, crayon, preparer

# Pointes de la voile, dont la hauteur vaut 1 : haut, droite, bas et gauche.
# L'origine est au croisement des baguettes, où s'attache le fil.
HAUT, DROITE = QPointF(0, -0.36), QPointF(0.38, 0)
BAS, GAUCHE = QPointF(0, 0.64), QPointF(-0.38, 0)

# Place de la voile autour de l'origine : gauche, haut, droite et bas
CADRE = (-0.42, -0.40, 0.42, 0.68)

BAGUETTES = "#7A5A40"

# Nombre de motifs
N_MOTIFS = 4


# 1 -- Voile -------------------------------------------------------------------


def _polygone(*points: QPointF) -> QPainterPath:
    """Forme fermée passant par des points."""

    forme = QPainterPath(points[0])
    for point in points[1:]:
        forme.lineTo(point)
    forme.closeSubpath()
    return forme


def dessiner_cerf_volant(
    painter: QPainter,
    centre: QPointF,
    taille: float,
    couleur: QColor | str,
    seconde: QColor | str,
    motif: int = 0,
) -> None:
    """
    Dessine la voile d'un cerf-volant, sans son fil ni sa queue.

    centre : croisement des baguettes ; taille : hauteur de la voile ;
    motif : 0 quartiers, 1 pointe, 2 losange, 3 bandes.
    """

    preparer(painter, centre, taille)
    voile = _polygone(HAUT, DROITE, BAS, GAUCHE)
    ombre = melanger(couleur, "#1B2038", 0.22)
    painter.setPen(Qt.PenStyle.NoPen)

    # -- Toile et motif ----------------------------------------------------------
    painter.fillPath(voile, QColor(couleur))
    croix = QPointF(0, 0)
    if motif == 0:
        painter.fillPath(_polygone(HAUT, DROITE, croix), QColor(seconde))
        painter.fillPath(_polygone(BAS, GAUCHE, croix), QColor(seconde))
    elif motif == 1:
        painter.fillPath(_polygone(HAUT, DROITE, GAUCHE), QColor(seconde))
        painter.fillPath(
            _polygone(HAUT, QPointF(0.19, -0.18), QPointF(-0.19, -0.18)),
            QColor(couleur),
        )
    elif motif == 2:
        painter.fillPath(
            _polygone(*(p * 0.62 + QPointF(0, 0.05) for p in (HAUT, DROITE, BAS))),
            QColor(seconde),
        )
        painter.fillPath(
            _polygone(*(p * 0.62 + QPointF(0, 0.05) for p in (HAUT, GAUCHE, BAS))),
            QColor(seconde),
        )
        painter.fillPath(
            _polygone(
                *(p * 0.26 + QPointF(0, 0.05) for p in (HAUT, DROITE, BAS, GAUCHE))
            ),
            ombre,
        )
    else:
        painter.save()
        painter.setClipPath(voile, Qt.ClipOperation.IntersectClip)
        for y in (-0.21, 0.13, 0.38):
            bande = [(-0.5, y), (0, y + 0.06), (0.5, y)]
            painter.setPen(crayon(seconde, 0.10))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawPath(courbe(bande))
        painter.restore()

    # -- Relief : la moitié droite est dans l'ombre ------------------------------
    painter.setPen(Qt.PenStyle.NoPen)
    painter.fillPath(_polygone(HAUT, DROITE, BAS), QColor(25, 25, 60, 42))
    painter.fillPath(_polygone(HAUT, croix, GAUCHE), QColor(255, 255, 255, 46))

    # -- Baguettes et ourlet -----------------------------------------------------
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(crayon(BAGUETTES, 0.022))
    painter.drawLine(HAUT, BAS)
    painter.drawPath(courbe([(-0.38, 0), (0, -0.012), (0.38, 0)]))
    painter.setPen(crayon(ombre, 0.028))
    painter.drawPath(voile)
    painter.restore()


# 2 -- Queue -------------------------------------------------------------------


def dessiner_queue(
    painter: QPainter,
    depart: QPointF,
    longueur: float,
    temps: float,
    couleurs: tuple,
    vent: float = 0.45,
) -> None:
    """
    Dessine la queue d'un cerf-volant, qui ondule, et ses nœuds de ruban.

    temps : avancement de l'ondulation, en radians ;
    vent : 0 pour une queue verticale, 1 pour une queue couchée vers la droite.
    """

    def point(part: float) -> QPointF:
        ondulation = 0.11 * part * math.sin(7.5 * part - temps)
        x = part * vent + ondulation
        y = part * math.sqrt(max(0.05, 1 - vent * vent)) + 0.35 * ondulation
        return depart + QPointF(x, y) * longueur

    n = 9
    trace = courbe([(p.x(), p.y()) for p in (point(i / n) for i in range(n + 1))])
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(crayon(melanger(couleurs[0], "#1B2038", 0.25), longueur * 0.024))
    painter.drawPath(trace)

    painter.setPen(Qt.PenStyle.NoPen)
    aile = longueur * 0.115
    for k, part in enumerate((0.30, 0.55, 0.80, 1.0)):
        ici, avant = point(part), point(part - 0.06)
        angle = math.degrees(math.atan2(ici.y() - avant.y(), ici.x() - avant.x()))
        painter.save()
        painter.translate(ici)
        painter.rotate(angle - 90)
        painter.setBrush(QColor(couleurs[k % len(couleurs)]))
        for cote in (-1, 1):
            noeud = QPainterPath(QPointF(0, 0))
            noeud.lineTo(cote * aile, -aile * 0.55)
            noeud.quadTo(cote * aile * 0.8, 0, cote * aile, aile * 0.55)
            noeud.closeSubpath()
            painter.drawPath(noeud)
        painter.restore()
