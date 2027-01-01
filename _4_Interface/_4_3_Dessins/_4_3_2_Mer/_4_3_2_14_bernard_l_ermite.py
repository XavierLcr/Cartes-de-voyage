################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_2_Mer                                         #
# 4.3.2.14 – Bernard-l'ermite                                                  #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math

from PyQt6.QtCore import QPointF, Qt
from PyQt6.QtGui import QColor, QLinearGradient, QPainter, QPainterPath

from _0_Utilitaires._0_02_couleurs import degrade_haut_bas, melanger
from _4_Interface._4_3_Dessins._4_3_0_outils import crayon, nageoire, preparer
from _4_Interface._4_3_Dessins._4_3_2_Mer._4_3_2_02_coquillage import _dessiner_vis

CARAPACE = "#E2653A"
CONTOUR = "#7E2A1C"
OEIL = "#1B1620"

# L'animal est décrit en volume, dans un repère où sa coquille mesure 1 :
# (vers l'avant, vers son côté gauche, au-dessus du sable). Son ``cap`` vaut 0
# quand il regarde à gauche, pi / 2 quand il nous fait face et pi à droite.

# Le sable est vu d'un peu haut : ce qui est plus près de nous est plus bas
PLONGEE = 0.36

# Hauteur du centre de la coquille au-dessus du sable, posée puis portée
COQUILLE_POSEE = 0.21
COQUILLE_PORTEE = 0.27

# Où se posent les quatre pattes quand il est immobile. Les pattes 0 et 3
# avancent ensemble, puis les pattes 1 et 2.
PIEDS = ((0.60, 0.32), (0.60, -0.32), (0.16, 0.38), (0.16, -0.38))


# 1 -- Volume ------------------------------------------------------------------


def projeter(avant: float, cote: float, haut: float, cap: float) -> QPointF:
    """Place un point du volume sur le dessin, le centre de l'animal en (0, 0)."""

    c, s = math.cos(cap), math.sin(cap)
    return QPointF(
        cote * s - avant * c,
        COQUILLE_POSEE + PLONGEE * (avant * s + cote * c) - haut,
    )


def _entre(a: QPointF, b: QPointF, t: float) -> QPointF:
    return a + (b - a) * t


# 2 -- Membres -----------------------------------------------------------------


def _dessiner_patte(
    painter: QPainter, hanche: QPointF, pied: QPointF, couleur: QColor
) -> None:
    """Patte pliée au genou, qui finit en pointe sur le sable."""

    longueur = math.hypot(pied.x() - hanche.x(), pied.y() - hanche.y())
    genou = _entre(hanche, pied, 0.52) - QPointF(0, 0.10 + 0.22 * longueur)
    cheville = _entre(genou, pied, 0.62) + QPointF((pied.x() - genou.x()) * 0.16, 0)

    segments = (
        (hanche, genou, 0.078),
        (genou, cheville, 0.062),
        (cheville, pied, 0.030),
    )
    for a, b, epaisseur in segments:
        painter.setPen(crayon(CONTOUR, epaisseur + 0.034))
        painter.drawLine(a, b)
    for a, b, epaisseur in segments:
        painter.setPen(crayon(couleur, epaisseur))
        painter.drawLine(a, b)
    # Lumière sur la cuisse
    painter.setPen(crayon(melanger(couleur, "#FFFFFF", 0.45), 0.022))
    painter.drawLine(
        _entre(hanche, genou, 0.35) - QPointF(0, 0.016),
        _entre(hanche, genou, 0.90) - QPointF(0, 0.016),
    )


def _dessiner_pince(
    painter: QPainter,
    epaule: QPointF,
    poignet: QPointF,
    bout: QPointF,
    taille: float,
    couleur: QColor,
    sens: float,
) -> None:
    """Bras et pince entrouverte. sens : côté où s'ouvre le petit doigt."""

    for teinte, epaisseur in ((QColor(CONTOUR), 0.110), (couleur, 0.076)):
        painter.setPen(crayon(teinte, epaisseur))
        painter.drawLine(epaule, poignet)

    direction = math.atan2(bout.y() - poignet.y(), bout.x() - poignet.x())
    painter.save()
    painter.translate(poignet)
    painter.rotate(math.degrees(direction))
    painter.scale(taille, taille * sens)
    trait = 0.034 / taille

    # Petit doigt mobile, puis la main et son gros doigt
    painter.setPen(crayon(CONTOUR, trait))
    painter.setBrush(melanger(couleur, CONTOUR, 0.22))
    painter.drawPath(
        nageoire(
            (0.30, 0.10),
            ((0.52, 0.52), (1.02, 0.20)),
            ((0.70, 0.16), (0.46, 0.00)),
        )
    )
    # La lumière vient toujours du haut du dessin, où que pointe la pince
    haut = QPointF(-math.sin(direction), -math.cos(direction) * sens) * 0.42
    volume = QLinearGradient(QPointF(0.5, 0) + haut, QPointF(0.5, 0) - haut)
    volume.setColorAt(0.0, melanger(couleur, "#FFFFFF", 0.42))
    volume.setColorAt(0.55, couleur)
    volume.setColorAt(1.0, melanger(couleur, CONTOUR, 0.30))
    painter.setBrush(volume)
    painter.drawPath(
        nageoire(
            (-0.08, 0.02),
            ((0.00, -0.46), (0.48, -0.42)),
            ((0.96, -0.38), (1.12, 0.06)),
            ((0.80, -0.08), (0.56, 0.02)),
            ((0.44, 0.36), (0.16, 0.32)),
            ((-0.06, 0.28), (-0.08, 0.02)),
        )
    )
    painter.restore()


def _dessiner_oeil_perle(
    painter: QPainter, base: QPointF, oeil: QPointF, taille: float
) -> None:
    """Œil noir et brillant au bout de sa tige. taille : 1 une fois sorti."""

    for teinte, epaisseur in (
        (QColor(CONTOUR), 0.062),
        (melanger(CARAPACE, "#FFFFFF", 0.42), 0.032),
    ):
        painter.setPen(crayon(teinte, epaisseur * taille))
        painter.drawLine(base, oeil)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(OEIL))
    painter.drawEllipse(oeil, 0.054 * taille, 0.060 * taille)
    painter.setBrush(QColor("#FFFFFF"))
    painter.drawEllipse(
        oeil + QPointF(-0.016, -0.022) * taille, 0.019 * taille, 0.019 * taille
    )


# 3 -- Fonction de création du bernard-l'ermite --------------------------------


def _dessiner_bernard(
    painter: QPainter,
    centre: QPointF,
    taille: float,
    couleur: QColor | str,
    cap: float,
    yeux: float = 1.0,
    corps: float = 1.0,
    pieds: list[QPointF] | None = None,
    angle_deg: float = 0.0,
    temps: float = 0.0,
) -> None:
    """
    Dessine un bernard-l'ermite dans un coquillage en vis de longueur ``taille``.

    yeux, corps : ce qui dépasse de la coquille, de 0 (caché) à 1 (sorti).
    pieds : position des pattes par rapport au centre, en longueurs de coquille.
    angle_deg : inclinaison du coquillage posé, qui se redresse quand il sort.
    temps : en secondes, pour balancer les antennes.
    """

    couleur = QColor(couleur)
    c, s = math.cos(cap), math.sin(cap)
    portee = (COQUILLE_PORTEE - COQUILLE_POSEE) * corps
    pieds = pieds or [projeter(*pied, 0, cap) for pied in PIEDS]

    preparer(painter, centre, taille)

    # Ombres du coquillage, puis de l'animal
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(70, 40, 20, 60))
    painter.save()
    painter.rotate(angle_deg)
    painter.drawEllipse(QPointF(0.02 * c, 0.17), 0.44 * abs(c) + 0.25 * s, 0.13)
    painter.restore()
    if corps > 0:
        painter.setBrush(QColor(70, 40, 20, round(48 * corps)))
        painter.drawEllipse(projeter(0.40, 0, 0, cap), 0.34, 0.12)

    # Tout sort de l'ouverture de la coquille, qui bascule quand il la porte
    bascule = angle_deg - 9 * c * corps
    a = math.radians(bascule)
    ouverture = QPointF(-0.28 * c * math.cos(a), -0.28 * c * math.sin(a) - portee)

    def sorti(avant: float, cote: float, haut: float, part: float = corps) -> QPointF:
        return _entre(ouverture, projeter(avant, cote, haut, cap), part)

    def proximite(avant: float, cote: float) -> float:
        return avant * s + cote * c

    def teinte(cote: int) -> QColor:
        # Le côté le plus loin de nous est dans l'ombre
        return melanger(CARAPACE, CONTOUR, 0.38 * max(0.0, -cote * c))

    def patte(i: int) -> None:
        avant, cote = PIEDS[i]
        hanche = sorti(0.24 + 0.30 * avant, 0.22 * cote, 0.19)
        _dessiner_patte(
            painter,
            hanche,
            _entre(hanche, pieds[i], corps),
            teinte(1 if cote > 0 else -1),
        )

    # Pattes derrière la coquille, de la plus lointaine à la plus proche
    ordre = sorted(range(4), key=lambda i: proximite(*PIEDS[i]))
    derriere = [i for i in ordre if proximite(*PIEDS[i]) < 0]
    if corps > 0:
        for i in derriere:
            patte(i)

    # Coquille
    painter.save()
    painter.translate(0, -portee)
    painter.rotate(bascule)
    _dessiner_vis(painter, couleur, melanger(couleur, "#4A1E1A", 0.60), cap)
    painter.restore()

    tete = sorti(0.44, 0, 0.25)

    if corps > 0:
        # Antennes
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(crayon(melanger(CARAPACE, CONTOUR, 0.45), 0.022))
        for cote in (-1, 1):
            vent = 0.05 * math.sin(2.1 * temps + 1.3 * cote)
            antenne = QPainterPath(tete)
            antenne.quadTo(
                sorti(0.58, 0.16 * cote, 0.66 + vent),
                sorti(0.86, 0.36 * cote, 0.68 + 1.8 * vent),
            )
            painter.drawPath(antenne)

        for i in ordre:
            if i not in derriere:
                patte(i)

        # Une pince est plus grosse que l'autre. Seule celle qui est plus loin
        # que la tête se dessine avant elle.
        def pince(cote: int) -> None:
            grosse = 1.0 if cote > 0 else 0.80
            _dessiner_pince(
                painter,
                sorti(0.42, 0.10 * cote, 0.17),
                sorti(0.58, 0.19 * cote, 0.17),
                sorti(0.86, 0.12 * cote, 0.09),
                0.30 * grosse * corps,
                teinte(cote),
                cote,
            )

        pinces = sorted((-1, 1), key=lambda cote: cote * c)
        loin = [cote for cote in pinces if proximite(0.28, 0.17 * cote) < 0]
        for cote in loin:
            pince(cote)

        # Tête
        painter.setPen(crayon(CONTOUR, 0.034))
        painter.setBrush(
            degrade_haut_bas(
                tete.y() - 0.12,
                tete.y() + 0.12,
                (0.0, melanger(CARAPACE, "#FFFFFF", 0.40)),
                (0.6, CARAPACE),
                (1.0, melanger(CARAPACE, CONTOUR, 0.30)),
            )
        )
        grosseur = 0.35 + 0.65 * corps
        painter.drawEllipse(tete, 0.150 * grosseur, 0.122 * grosseur)
        for cote in pinces:
            if cote not in loin:
                pince(cote)

    # Yeux, les premiers à sortir
    if yeux > 0:
        for cote in (-1, 1) if c >= 0 else (1, -1):
            base = tete + QPointF(0.055 * cote * s - 0.03 * c, -0.07 * corps)
            ecart = QPointF(0.085 * cote * s - 0.10 * c, 0.05 * cote * c - 0.19)
            # Ils grandissent en sortant de l'ombre de la coquille
            _dessiner_oeil_perle(painter, base, base + ecart * yeux, min(1, 2 * yeux))

    painter.restore()
