################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_4_Transports/_4_3_4_2_avion                   #
# 4.3.4.2.2 – Fonction de dessin d'un avion de ligne                           #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

from functools import lru_cache
from typing import NamedTuple

from PyQt6.QtCore import QLineF, QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QBrush,
    QColor,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
)

from _4_Interface._4_3_Dessins._4_3_4_Transports._4_3_4_2_avion._4_3_4_2_1_lumieres import (
    dessiner_lumiere_avion,
)


# 1 -- Dimensions et formes ----------------------------------------------------


# L'avion est dessiné en mètres, d'après les cotes d'un Airbus A380 : l'origine
# est au milieu du fuselage, le nez est à droite et l'aile droite est en bas.
LONGUEUR = 72.7
RAYON_FUSELAGE = 3.57

# Réacteurs de l'aile droite : abscisse de l'entrée d'air et distance à l'axe.
REACTEURS = ((11.6, 14.9), (3.4, 25.7))


class _Formes(NamedTuple):
    """Contours de l'avion ; ceux des ailes sont donnés pour le côté droit."""

    aile: QPainterPath
    bord_attaque: QPainterPath
    ailette: QPainterPath
    empennage: QPainterPath
    carenage: QPainterPath
    fuselage: QPainterPath
    livree: QPainterPath
    filet: QPainterPath
    pare_brise: QPainterPath
    derive: QPainterPath
    ombre_derive: QPainterPath
    ombre_fuselage: QPainterPath
    nacelle: QPainterPath


def _contour(depart: tuple, *etapes: tuple, ferme: bool = True) -> QPainterPath:
    """
    Trace un contour. Chaque étape contient deux nombres (segment droit), quatre
    (courbe à un point de contrôle) ou six (courbe à deux points de contrôle).
    """

    chemin = QPainterPath(QPointF(*depart))
    for etape in etapes:
        if len(etape) == 2:
            chemin.lineTo(*etape)
        elif len(etape) == 4:
            chemin.quadTo(*etape)
        else:
            chemin.cubicTo(*etape)

    if ferme:
        chemin.closeSubpath()
    return chemin


@lru_cache(maxsize=1)
def _formes() -> _Formes:
    """Prépare une seule fois les contours, indépendants de la taille."""

    fuselage = _contour(
        (36.35, 0.0),
        (36.2, 1.9, 32.6, 3.4, 27.5, RAYON_FUSELAGE),
        (-11.0, RAYON_FUSELAGE),
        (-22.0, 3.5, -31.0, 1.7, -36.0, 0.75),
        (-36.7, 0.0, -36.0, -0.75),
        (-31.0, -1.7, -22.0, -3.5, -11.0, -RAYON_FUSELAGE),
        (27.5, -RAYON_FUSELAGE),
        (32.6, -3.4, 36.2, -1.9, 36.35, 0.0),
    )

    # La couleur de la compagnie couvre l'arrière, avec un bord en vague.
    vague = _contour(
        (-13.5, -4.0), (-17.5, -1.2, -20.5, 1.2, -24.5, 4.0), (-38, 4), (-38, -4)
    )
    filet = _contour(
        (-10.6, -4.0),
        (-14.6, -1.2, -17.6, 1.2, -21.6, 4.0),
        (-23.4, 4.0),
        (-19.4, 1.2, -16.4, -1.2, -12.4, -4.0),
    )

    aile = _contour(
        (17.0, 2.8),
        (13.0, 5.6, 8.6, 10.0),
        (-12.4, 37.9),
        (-13.6, 39.3, -15.4, 39.4),
        (-16.8, 39.4),
        (-8.8, 15.4),
        (-7.4, 11.4, -8.2, 2.8),
    )
    empennage = _contour(
        (-22.6, 1.4),
        (-33.4, 14.0),
        (-34.4, 15.2, -35.8, 15.2),
        (-37.4, 15.2),
        (-33.6, 1.0),
    )

    # Les ombres sont limitées aux surfaces qui les reçoivent.
    ombre_derive = _contour((-24.0, 0.3), (-32.4, 5.2), (-37.0, 5.2), (-37.4, 0.3))
    ombre_fuselage = _contour((-20.0, 3.0), (20.0, 3.0), (20.0, 6.8), (-20.0, 6.8))

    return _Formes(
        aile=aile,
        bord_attaque=_contour(
            (17.0, 2.8), (13.0, 5.6, 8.6, 10.0), (-12.4, 37.9), ferme=False
        ),
        ailette=_contour((-11.9, 38.5), (-17.6, 40.0), (-18.6, 39.4), (-14.4, 38.7)),
        empennage=empennage,
        carenage=_contour(
            (19.0, 0.0),
            (16.5, 4.3, 7.0, 4.7),
            (-3.0, 4.7),
            (-10.0, 4.5, -14.0, 0.0),
        ),
        fuselage=fuselage,
        livree=vague.intersected(fuselage),
        filet=filet.intersected(fuselage),
        pare_brise=_contour(
            (30.9, 2.65),
            (33.6, 2.3, 34.9, 1.1, 34.9, 0.0),
            (34.9, -1.1, 33.6, -2.3, 30.9, -2.65),
            (31.6, -1.7),
            (32.9, -1.4, 33.3, -0.7, 33.3, 0.0),
            (33.3, 0.7, 32.9, 1.4, 31.6, 1.7),
        ),
        derive=_contour(
            (-19.5, 0.0),
            (-25.0, 0.62, -30.0, 0.62),
            (-37.6, 0.45),
            (-38.2, 0.0, -37.6, -0.45),
            (-30.0, -0.62),
            (-25.0, -0.62, -19.5, 0.0),
        ),
        ombre_derive=ombre_derive.intersected(empennage.united(fuselage)),
        ombre_fuselage=ombre_fuselage.intersected(aile),
        # Nacelle dont l'entrée d'air est à l'abscisse 0 et l'axe à la distance 0.
        nacelle=_contour(
            (0.0, -1.75),
            (-2.2, -2.25, -5.2, -1.75),
            (-7.6, -0.85),
            (-7.6, 0.85),
            (-5.2, 1.75),
            (-2.2, 2.25, 0.0, 1.75),
        ),
    )


# 2 -- Parties de l'avion ------------------------------------------------------


def _degrade(p1: tuple, p2: tuple, *couleurs: QColor) -> QBrush:
    """Dégradé régulier entre deux points."""

    degrade = QLinearGradient(QPointF(*p1), QPointF(*p2))
    for i, couleur in enumerate(couleurs):
        degrade.setColorAt(i / (len(couleurs) - 1), couleur)
    return QBrush(degrade)


def _dessiner_reacteurs(
    painter: QPainter, nacelle: QColor, pylone: QColor, entree: QColor
) -> None:
    """Deux réacteurs, dont le mât se prolonge sous l'aile."""

    for x, y in REACTEURS:

        painter.setBrush(pylone)
        painter.drawRect(QRectF(x - 9.5, y - 0.45, 7.0, 0.9))

        # Tuyère, puis capot éclairé par le haut.
        painter.setBrush(entree)
        painter.drawRect(QRectF(x - 8.6, y - 0.6, 2.0, 1.2))

        painter.save()
        painter.translate(x, y)
        painter.setBrush(
            _degrade((0, -2.1), (0, 2.1), nacelle.lighter(108), nacelle.darker(128))
        )
        painter.drawPath(_formes().nacelle)

        # Lèvre de l'entrée d'air et soufflante, à peine visibles d'en haut.
        painter.setBrush(entree)
        painter.drawRoundedRect(QRectF(-0.75, -1.75, 1.15, 3.5), 0.55, 1.6)
        painter.restore()


def _dessiner_aile(painter: QPainter, claire: QColor, foncee: QColor) -> None:
    """Aile droite : la gauche s'obtient par symétrie."""

    formes = _formes()

    # Carénages des volets, qui dépassent du bord de fuite.
    painter.setBrush(foncee.darker(112))
    for x, y in ((-7.2, 8.2), (-9.0, 13.6), (-10.9, 20.4), (-13.0, 26.8)):
        painter.drawRoundedRect(QRectF(x - 2.4, y - 0.5, 6.4, 1.0), 0.5, 0.5)

    painter.setBrush(_degrade((10.0, 3.0), (-13.0, 38.0), claire, foncee))
    painter.drawPath(formes.aile)

    # Panneaux mobiles : volets, aérofreins et aileron.
    painter.setPen(QPen(foncee.darker(128), 0.28))
    painter.drawLines(
        [
            QLineF(-4.2, 4.6, -5.6, 15.2),
            QLineF(-5.6, 15.2, -11.6, 30.2),
            QLineF(-11.6, 30.2, -14.6, 38.4),
            QLineF(-5.6, 15.2, -8.8, 15.4),
            QLineF(-11.6, 30.2, -13.8, 30.4),
            QLineF(-2.4, 11.0, -3.6, 15.4),
            QLineF(-3.6, 15.4, -8.4, 27.4),
            QLineF(-4.9, 18.9, -7.2, 19.2),
            QLineF(-6.4, 22.6, -8.7, 22.9),
        ]
    )

    # Becs du bord d'attaque, en métal poli.
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(QPen(claire.lighter(112), 0.6))
    painter.drawPath(formes.bord_attaque)
    painter.setPen(Qt.PenStyle.NoPen)


def _dessiner_fuselage(
    painter: QPainter,
    couleur: QColor,
    couleur_vitre: QColor,
    couleur_livree: QColor,
    couleur_accent: QColor,
) -> None:
    """Fuselage, livrée de la compagnie, vitres et dérive."""

    formes = _formes()
    haut = (0.0, -RAYON_FUSELAGE)
    bas = (0.0, RAYON_FUSELAGE)

    painter.setBrush(
        _degrade(
            haut,
            bas,
            couleur.darker(106),
            couleur.lighter(112),
            couleur.lighter(106),
            couleur.darker(110),
            couleur.darker(136),
        )
    )
    painter.drawPath(formes.fuselage)

    painter.setBrush(couleur_accent)
    painter.drawPath(formes.filet)
    painter.setBrush(
        _degrade(
            haut,
            bas,
            couleur_livree.lighter(112),
            couleur_livree.lighter(130),
            couleur_livree,
            couleur_livree.darker(145),
        )
    )
    painter.drawPath(formes.livree)

    # Hublots du pont supérieur, en deux rangées, et contour des portes.
    hublots = QPen(couleur_vitre, 0.62, Qt.PenStyle.CustomDashLine)
    hublots.setCapStyle(Qt.PenCapStyle.FlatCap)
    hublots.setDashPattern([1.1, 1.5])
    painter.setPen(hublots)
    painter.drawLines(
        [QLineF(26.4, y, -10.0 if y < 0 else -14.0, y) for y in (-2.65, 2.65)]
    )
    painter.setPen(QPen(couleur.darker(135), 0.22))
    painter.setBrush(couleur)
    for x in (27.4, 11.8):
        painter.drawRect(QRectF(x, -3.3, 1.2, 1.5))
        painter.drawRect(QRectF(x, 1.8, 1.2, 1.5))

    # Antennes et radôme de liaison par satellite, sur l'arête.
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(couleur.darker(118))
    painter.drawEllipse(QRectF(1.0, -0.75, 4.6, 1.5))
    painter.drawRect(QRectF(19.0, -0.14, 1.4, 0.28))
    painter.drawRect(QRectF(-6.0, -0.14, 1.4, 0.28))

    # Pare-brise, coupé par ses montants.
    painter.setBrush(couleur_vitre)
    painter.drawPath(formes.pare_brise)
    painter.setPen(QPen(couleur, 0.24))
    painter.drawLines(
        [
            QLineF(33.0, 0.0, 35.2, 0.0),
            QLineF(32.6, -1.2, 34.4, -1.8),
            QLineF(32.6, 1.2, 34.4, 1.8),
        ]
    )
    painter.setPen(Qt.PenStyle.NoPen)

    # Dérive vue par la tranche, et son ombre sur l'empennage droit.
    painter.setBrush(QColor(20, 30, 40, 46))
    painter.drawPath(formes.ombre_derive)
    painter.setBrush(
        _degrade(
            (0, -0.6),
            (0, 0.6),
            couleur_livree.lighter(165),
            couleur_livree.darker(125),
        )
    )
    painter.drawPath(formes.derive)


# 3 -- Avion de ligne ----------------------------------------------------------


def _dessiner_avion_ligne(
    painter: QPainter,
    centre: QPointF,
    taille: float,
    rotation: float = 0.0,
    **kwargs,
) -> None:
    """
    Dessine un gros avion de ligne vu de dessus, aux proportions d'un Airbus A380.

    L'avion pointe vers la droite lorsque `rotation` (en degrés) vaut 0, et
    `taille` est la longueur de son fuselage.
    """

    if taille <= 0:
        return

    couleur = QColor(kwargs.get("couleur", "#EEF1F3"))
    couleur_secondaire = QColor(kwargs.get("couleur_secondaire", "#C0CAD1"))
    couleur_vitre = QColor(kwargs.get("couleur_vitre", "#2F4552"))
    couleur_moteur = QColor(kwargs.get("couleur_moteur", "#E3E8EB"))
    couleur_entree_moteur = QColor(kwargs.get("couleur_entree_moteur", "#3E4A52"))
    couleur_livree = QColor(kwargs.get("couleur_livree", "#1F6A78"))
    couleur_accent = QColor(kwargs.get("couleur_accent", "#EE7A5E"))

    formes = _formes()
    echelle = taille / LONGUEUR

    painter.save()
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.translate(centre)
    painter.rotate(rotation)
    painter.scale(echelle, echelle)
    painter.setPen(Qt.PenStyle.NoPen)

    # L'aile gauche, en haut, reçoit plus de lumière que la droite.
    for cote, eclat in ((-1, 108), (1, 97)):

        claire = couleur_secondaire.lighter(eclat + 8)
        foncee = couleur_secondaire.lighter(eclat - 8)

        painter.save()
        painter.scale(1.0, cote)
        _dessiner_reacteurs(
            painter,
            nacelle=couleur_moteur.lighter(eclat),
            pylone=foncee.darker(118),
            entree=couleur_entree_moteur,
        )

        painter.setBrush(_degrade((-24, 2), (-35, 15), claire, foncee))
        painter.drawPath(formes.empennage)
        painter.setPen(QPen(foncee.darker(125), 0.26))
        painter.drawLine(QLineF(-31.4, 2.2, -35.6, 14.6))
        painter.setPen(Qt.PenStyle.NoPen)

        _dessiner_aile(painter, claire, foncee)
        painter.setBrush(couleur_livree)
        painter.drawPath(formes.ailette)

        # Feux de position : ils restent visibles entre deux éclats.
        painter.setBrush(
            QColor(
                kwargs.get("lumieres_gauche", "#FF3030")
                if cote < 0
                else kwargs.get("lumieres_droite", "#35FF70")
            )
        )
        painter.drawEllipse(QPointF(-12.3, 38.1), 0.75, 0.75)
        painter.restore()

    # Carénage de la voilure et ombre du fuselage sur l'aile droite.
    painter.setBrush(couleur_secondaire.lighter(108))
    painter.drawPath(formes.carenage)
    painter.scale(1.0, -1.0)
    painter.drawPath(formes.carenage)
    painter.scale(1.0, -1.0)
    painter.setBrush(
        _degrade((0, 3.4), (0, 6.8), QColor(20, 30, 40, 70), QColor(20, 30, 40, 0))
    )
    painter.drawPath(formes.ombre_fuselage)

    _dessiner_fuselage(painter, couleur, couleur_vitre, couleur_livree, couleur_accent)

    # Éclats : bouts d'ailes et cône de queue.
    if kwargs.get("lumieres", False):

        rayon = LONGUEUR * 0.08
        for x, y, clef, defaut, part in (
            (-12.3, -38.1, "lumieres_gauche", "#FF3030", 1.0),
            (-12.3, 38.1, "lumieres_droite", "#35FF70", 1.0),
            (-36.4, 0.0, "lumieres_centre", "#FFFFFF", 0.8),
        ):
            dessiner_lumiere_avion(
                painter, QPointF(x, y), kwargs.get(clef, defaut), rayon * part
            )

    painter.restore()
