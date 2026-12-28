################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_4_Transports/_4_3_4_2_avion                   #
# 4.3.4.2.3 – Classe de création d'un avion de chasse Dassault Rafale          #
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


# L'avion est dessiné en mètres, d'après les cotes d'un Rafale C : l'origine est
# au milieu du fuselage, le nez est à droite et l'aile droite est en bas.
LONGUEUR = 15.3


class _Formes(NamedTuple):
    """Contours de l'avion ; ceux des ailes sont donnés pour le côté droit."""

    aile: QPainterPath
    bord_attaque: QPainterPath
    canard: QPainterPath
    entree_air: QPainterPath
    missile: QPainterPath
    fuselage: QPainterPath
    radome: QPainterPath
    arete: QPainterPath
    verriere: QPainterPath
    derive: QPainterPath
    ombre_derive: QPainterPath
    ombre_fuselage: QPainterPath
    tuyere: QPainterPath
    flamme: QPainterPath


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
        (7.65, 0.0),
        (6.8, 0.36, 5.8, 0.56, 4.7, 0.62),
        (3.2, 0.74),
        (1.6, 1.02, 0.0, 1.10),
        (-4.2, 1.08),
        (-5.6, 1.04, -6.35, 0.94),
        (-6.35, -0.94),
        (-5.6, -1.04, -4.2, -1.08),
        (0.0, -1.10),
        (1.6, -1.02, 3.2, -0.74),
        (4.7, -0.62),
        (5.8, -0.56, 6.8, -0.36, 7.65, 0.0),
    )

    aile = _contour(
        (3.0, 0.72), (1.7, 1.0, 0.75, 1.62), (-2.9, 4.82), (-4.45, 4.82), (-5.15, 0.9)
    )

    # Les ombres sont limitées aux surfaces qui les reçoivent.
    ombre_derive = _contour((-3.0, 0.05), (-5.1, 1.7), (-6.3, 1.7), (-6.6, 0.05))
    ombre_fuselage = _contour((-5.4, 1.0), (2.4, 1.0), (2.4, 1.75), (-5.4, 1.75))

    return _Formes(
        aile=aile,
        bord_attaque=_contour(
            (3.0, 0.72), (1.7, 1.0, 0.75, 1.62), (-2.9, 4.82), ferme=False
        ),
        canard=_contour(
            (4.25, 0.6), (2.75, 2.62), (2.45, 2.80, 2.05, 2.78), (2.55, 0.7)
        ),
        entree_air=_contour(
            (3.75, 0.64), (3.6, 1.12), (2.9, 1.24), (0.8, 1.26, -1.4, 1.02), (-1.4, 0.7)
        ),
        missile=_contour(
            (-0.75, 0.0),
            (-1.0, 0.10, -1.5, 0.10),
            (-4.6, 0.10),
            (-4.6, -0.10),
            (-1.5, -0.10),
            (-1.0, -0.10, -0.75, 0.0),
        ),
        fuselage=fuselage,
        radome=_contour((5.95, -2), (5.95, 2), (9, 2), (9, -2)).intersected(fuselage),
        arete=_contour(
            (3.4, 0.0),
            (2.4, 0.34, 1.0, 0.30),
            (-3.4, 0.14),
            (-3.4, -0.14),
            (1.0, -0.30),
            (2.4, -0.34, 3.4, 0.0),
        ),
        verriere=_contour(
            (5.45, 0.0),
            (5.25, 0.34, 4.7, 0.42, 4.2, 0.42),
            (3.4, 0.42, 2.9, 0.26, 2.55, 0.0),
            (2.9, -0.26, 3.4, -0.42, 4.2, -0.42),
            (4.7, -0.42, 5.25, -0.34, 5.45, 0.0),
        ),
        derive=_contour(
            (-2.3, 0.0),
            (-3.8, 0.13, -5.0, 0.13),
            (-7.0, 0.10),
            (-7.25, 0.0, -7.0, -0.10),
            (-5.0, -0.13),
            (-3.8, -0.13, -2.3, 0.0),
        ),
        ombre_derive=ombre_derive.intersected(aile.united(fuselage)),
        ombre_fuselage=ombre_fuselage.intersected(aile),
        # Tuyère et flamme d'un des deux moteurs, centrées sur son axe.
        tuyere=_contour((-6.2, -0.43), (-7.45, -0.33), (-7.45, 0.33), (-6.2, 0.43)),
        flamme=_contour(
            (-7.3, -0.27),
            (-8.6, -0.30, -10.4, 0.0),
            (-8.6, 0.30, -7.3, 0.27),
        ),
    )


# 2 -- Parties de l'avion ------------------------------------------------------


def _degrade(p1: tuple, p2: tuple, *couleurs: QColor) -> QBrush:
    """Dégradé régulier entre deux points."""

    degrade = QLinearGradient(QPointF(*p1), QPointF(*p2))
    for i, couleur in enumerate(couleurs):
        degrade.setColorAt(i / (len(couleurs) - 1), couleur)
    return QBrush(degrade)


def _dessiner_moteurs(painter: QPainter, postcombustion: float) -> None:
    """Deux tuyères aux volets métalliques, avec leur flamme éventuelle."""

    formes = _formes()

    for y in (-0.48, 0.48):

        painter.save()
        painter.translate(0.0, y)

        if postcombustion > 0:
            flamme = [QColor("#BFE4FF"), QColor("#FFB04A"), QColor("#FF6A2A")]
            for couleur, alpha in zip(flamme, (240, 200, 0)):
                couleur.setAlpha(round(alpha * min(1.0, postcombustion)))
            painter.setBrush(_degrade((-7.3, 0), (-10.4, 0), *flamme))
            painter.drawPath(formes.flamme)

        painter.setBrush(
            _degrade(
                (0, -0.43),
                (0, 0.43),
                QColor("#6B7076"),
                QColor("#A3A8AD"),
                QColor("#3A3E44"),
            )
        )
        painter.drawPath(formes.tuyere)
        painter.setPen(QPen(QColor("#33373D"), 0.05))
        painter.drawLines(
            [QLineF(-6.3, 1.25 * v, -7.4, v) for v in (-0.2, -0.07, 0.07, 0.2)]
        )
        painter.setPen(Qt.PenStyle.NoPen)
        painter.restore()


def _dessiner_cocarde(painter: QPainter, centre: QPointF) -> None:
    """Cocarde française : bleu au centre, blanc, puis rouge à l'extérieur."""

    for couleur, rayon in (("#C8505A", 0.46), ("#EDF0F3", 0.31), ("#3C5A96", 0.16)):
        painter.setBrush(QColor(couleur))
        painter.drawEllipse(centre, rayon, rayon)


def _dessiner_aile(
    painter: QPainter, claire: QColor, foncee: QColor, couleur_missile: QColor
) -> None:
    """Demi-voilure droite et plan canard : la gauche s'obtient par symétrie."""

    formes = _formes()
    joint = QPen(foncee.darker(132), 0.06)

    # Bidon sous l'aile, dont le nez dépasse du bord d'attaque.
    painter.setBrush(foncee.darker(118))
    painter.drawEllipse(QRectF(-4.6, 1.86, 6.2, 0.62))

    # Missile et son rail, en bout d'aile.
    painter.save()
    painter.translate(0.0, 4.97)
    painter.setBrush(couleur_missile)
    painter.drawPath(formes.missile)
    painter.drawPath(
        _contour((-3.7, -0.28), (-4.1, -0.28), (-4.55, 0), (-4.1, 0.28), (-3.7, 0.28))
    )
    painter.setBrush(foncee.darker(150))
    painter.drawRect(QRectF(-1.55, -0.10, 0.18, 0.20))
    painter.restore()

    painter.setBrush(_degrade((1.5, 1.0), (-3.6, 4.8), claire, foncee))
    painter.drawPath(formes.aile)
    painter.setBrush(foncee.darker(125))
    painter.drawRect(QRectF(-4.45, 4.72, 1.75, 0.16))

    # Élevons, becs et trappes.
    painter.setPen(joint)
    painter.drawLines(
        [
            QLineF(-4.25, 1.15, -3.75, 4.72),
            QLineF(-4.0, 2.95, -4.75, 3.0),
            QLineF(0.0, 1.95, -2.75, 4.35),
            QLineF(-0.7, 1.2, -1.0, 2.65),
            QLineF(-2.4, 1.2, -2.6, 3.85),
        ]
    )
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(QPen(claire.lighter(114), 0.13))
    painter.drawPath(formes.bord_attaque)
    painter.setPen(Qt.PenStyle.NoPen)

    _dessiner_cocarde(painter, QPointF(-2.65, 2.75))

    # Entrée d'air, puis canard qui la recouvre.
    painter.setBrush(foncee.darker(112))
    painter.drawPath(formes.entree_air)
    painter.setBrush(QColor("#2B333D"))
    painter.drawPath(_contour((3.78, 0.6), (3.62, 1.14), (3.42, 1.17), (3.5, 0.6)))

    painter.setBrush(_degrade((4.0, 0.6), (2.1, 2.8), claire.lighter(106), foncee))
    painter.drawPath(formes.canard)
    painter.setPen(joint)
    painter.drawLine(QLineF(3.9, 0.95, 2.55, 2.7))
    painter.setPen(Qt.PenStyle.NoPen)


def _dessiner_fuselage(
    painter: QPainter,
    couleur: QColor,
    couleur_secondaire: QColor,
    couleur_vitre: QColor,
) -> None:
    """Fuselage, verrière et dérive."""

    formes = _formes()

    painter.setBrush(
        _degrade(
            (0, -1.1),
            (0, 1.1),
            couleur,
            couleur.lighter(120),
            couleur.lighter(108),
            couleur.darker(112),
            couleur.darker(138),
        )
    )
    painter.drawPath(formes.fuselage)

    # Radôme plus sombre et perche de ravitaillement, décalée à droite.
    painter.setBrush(
        _degrade(
            (0, -0.5),
            (0, 0.5),
            couleur_secondaire.lighter(125),
            couleur_secondaire,
            couleur_secondaire.darker(135),
        )
    )
    painter.drawPath(formes.radome)
    painter.setPen(QPen(couleur_secondaire.darker(125), 0.11))
    painter.drawLine(QLineF(5.0, 0.52, 6.55, 0.56))

    # Joints des panneaux.
    painter.setPen(QPen(couleur_secondaire.darker(108), 0.05))
    painter.drawLines(
        [
            QLineF(5.95, -0.5, 5.95, 0.5),
            QLineF(1.6, -0.95, 1.6, 0.95),
            QLineF(-0.6, -1.05, -0.6, 1.05),
            QLineF(-3.1, -1.05, -3.1, 1.05),
            QLineF(-4.9, -1.0, -4.9, 1.0),
            QLineF(1.6, -0.6, -4.9, -0.62),
            QLineF(1.6, 0.6, -4.9, 0.62),
        ]
    )
    painter.setPen(Qt.PenStyle.NoPen)

    # Arête dorsale, puis optronique devant le pare-brise.
    painter.setBrush(
        _degrade((0, -0.32), (0, 0.32), couleur.lighter(124), couleur.darker(116))
    )
    painter.drawPath(formes.arete)
    painter.setBrush(couleur_vitre)
    painter.drawEllipse(QPointF(5.72, -0.14), 0.11, 0.11)

    # Verrière, son montant et son reflet.
    painter.setBrush(couleur_secondaire.darker(125))
    painter.drawPath(formes.verriere)
    painter.save()
    painter.translate(4.05, 0.0)
    painter.scale(0.90, 0.82)
    painter.translate(-4.05, 0.0)
    painter.setBrush(
        _degrade((4.6, -0.4), (3.9, 0.45), couleur_vitre.lighter(190), couleur_vitre)
    )
    painter.drawPath(formes.verriere)
    painter.restore()
    painter.setPen(QPen(couleur_secondaire.darker(125), 0.09))
    painter.drawLine(QLineF(4.72, -0.38, 4.72, 0.38))
    painter.setPen(QPen(QColor(255, 255, 255, 150), 0.09, cap=Qt.PenCapStyle.RoundCap))
    painter.drawLine(QLineF(4.45, -0.20, 3.45, -0.17))
    painter.setPen(Qt.PenStyle.NoPen)

    # Dérive vue par la tranche, et son ombre sur le côté droit.
    painter.setBrush(QColor(20, 28, 40, 55))
    painter.drawPath(formes.ombre_derive)
    painter.setBrush(
        _degrade(
            (0, -0.13), (0, 0.13), couleur.lighter(125), couleur_secondaire.darker(118)
        )
    )
    painter.drawPath(formes.derive)


# 3 -- Rafale ------------------------------------------------------------------


def _dessiner_rafale(
    painter: QPainter,
    centre: QPointF,
    taille: float,
    rotation: float = 0.0,
    **kwargs,
) -> None:
    """
    Dessine un Rafale vu de dessus.

    L'avion pointe vers la droite lorsque `rotation` (en degrés) vaut 0, et
    `taille` est sa longueur. `postcombustion`, entre 0 et 1, allume les moteurs.
    """

    if taille <= 0:
        return

    couleur = QColor(kwargs.get("couleur", "#AAB4C2"))
    couleur_secondaire = QColor(kwargs.get("couleur_secondaire", "#7F8B99"))
    couleur_vitre = QColor(kwargs.get("couleur_vitre", "#22394B"))
    couleur_missile = QColor(kwargs.get("couleur_missile", "#DCE1E6"))

    echelle = taille / LONGUEUR

    painter.save()
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.translate(centre)
    painter.rotate(rotation)
    painter.scale(echelle, echelle)
    painter.setPen(Qt.PenStyle.NoPen)

    _dessiner_moteurs(painter, kwargs.get("postcombustion", 0.0))

    # L'aile gauche, en haut, reçoit plus de lumière que la droite.
    for cote, eclat in ((-1, 106), (1, 95)):

        painter.save()
        painter.scale(1.0, cote)
        _dessiner_aile(
            painter,
            claire=couleur.lighter(eclat + 6),
            foncee=couleur.lighter(eclat - 8),
            couleur_missile=couleur_missile.lighter(eclat),
        )

        # Feux de position : ils restent visibles entre deux éclats.
        painter.setBrush(
            QColor(
                kwargs.get("lumieres_gauche", "#FF3030")
                if cote < 0
                else kwargs.get("lumieres_droite", "#35FF70")
            )
        )
        painter.drawEllipse(QPointF(-2.75, 4.78), 0.13, 0.13)
        painter.restore()

    # Ombre du fuselage sur l'aile droite.
    painter.setBrush(
        _degrade((0, 1.0), (0, 1.75), QColor(20, 28, 40, 80), QColor(20, 28, 40, 0))
    )
    painter.drawPath(_formes().ombre_fuselage)

    _dessiner_fuselage(painter, couleur, couleur_secondaire, couleur_vitre)

    # Éclats : bouts d'ailes et sommet de la dérive.
    if kwargs.get("lumieres", False):

        rayon = LONGUEUR * 0.06
        for x, y, clef, defaut, part in (
            (-2.75, -4.78, "lumieres_gauche", "#FF3030", 1.0),
            (-2.75, 4.78, "lumieres_droite", "#35FF70", 1.0),
            (-7.0, 0.0, "lumieres_centre", "#FFFFFF", 0.8),
        ):
            dessiner_lumiere_avion(
                painter, QPointF(x, y), kwargs.get(clef, defaut), rayon * part
            )

    painter.restore()
