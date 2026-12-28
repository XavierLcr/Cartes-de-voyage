################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_5_Gares                                       #
# 4.3.5.2 – Classe de création d'une gare ancienne                             #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import math
import random

from datetime import datetime

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QBrush,
    QColor,
    QFont,
    QFontMetricsF,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPolygonF,
    QRadialGradient,
)


# 1 -- Repère et fonctions utilitaires -----------------------------------------


# La gare est dessinée dans le même repère que le train (environ 31 unités par
# mètre), pour que leurs proportions s'accordent. L'altitude 0 est le dessus du
# rail avant et les hauteurs sont négatives.
#
# À quai, le train couvre les abscisses 147 à 848 et monte jusqu'à -128 : ce qui
# doit rester visible se place à côté de lui ou plus haut.
LARGEUR = 995.0
MILIEU = LARGEUR / 2
HAUTEUR = 300.0  # hauteur minimale au-dessus du rail
Y_NEZ = -30.0  # bord du quai, côté voie
Y_PIED = -50.0  # fond du quai, au pied du mur
Y_AVANT = 58.0  # bord du quai de devant, qui cache le bas du ballast


def _avec_alpha(couleur: QColor | str, alpha: int) -> QColor:
    """Retourne une copie de la couleur avec l'alpha demandé."""
    c = QColor(couleur)
    c.setAlpha(max(0, min(255, alpha)))
    return c


def _melanger(couleur_1: QColor | str, couleur_2: QColor | str, t: float) -> QColor:
    """Mélange deux couleurs en RGB : `t=0` donne la première, `t=1` la seconde."""
    r1, v1, b1, _ = QColor(couleur_1).getRgb()
    r2, v2, b2, _ = QColor(couleur_2).getRgb()
    t = max(0.0, min(1.0, t))

    return QColor(
        round(r1 + (r2 - r1) * t), round(v1 + (v2 - v1) * t), round(b1 + (b2 - b1) * t)
    )


def _eclaircir(couleur: QColor | str, t: float = 0.20) -> QColor:
    """Éclaircit une couleur."""
    return _melanger(couleur, "#FFFFFF", t)


def _assombrir(couleur: QColor | str, t: float = 0.20) -> QColor:
    """Assombrit une couleur."""
    return _melanger(couleur, "#000000", t)


def _vertical(y1: float, y2: float, *etapes: tuple) -> QBrush:
    """Dégradé du haut vers le bas, à partir de couples (position, couleur)."""
    degrade = QLinearGradient(0.0, y1, 0.0, y2)
    for position, couleur in etapes:
        degrade.setColorAt(position, QColor(couleur))
    return QBrush(degrade)


def _horizontal(x1: float, x2: float, *etapes: tuple) -> QBrush:
    """Dégradé de la gauche vers la droite."""
    degrade = QLinearGradient(x1, 0.0, x2, 0.0)
    for position, couleur in etapes:
        degrade.setColorAt(position, QColor(couleur))
    return QBrush(degrade)


def _pan(y1: float, y2: float, couleur: QColor | str) -> QBrush:
    """Surface verticale, un peu plus claire en haut."""
    return _vertical(
        y1, y2, (0.0, _eclaircir(couleur, 0.10)), (1.0, _assombrir(couleur, 0.12))
    )


def _colonne(x1: float, x2: float, couleur: QColor | str) -> QBrush:
    """Poteau rond, éclairé par la gauche."""
    return _horizontal(
        x1,
        x2,
        (0.0, _assombrir(couleur, 0.15)),
        (0.30, _eclaircir(couleur, 0.28)),
        (1.0, _assombrir(couleur, 0.35)),
    )


def _bloc(
    painter: QPainter,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    pinceau: QBrush | QColor | str,
    rayon: float = 0.0,
) -> None:
    """Remplit un rectangle, donné par ses bords, aux coins arrondis."""
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(pinceau) if isinstance(pinceau, str) else pinceau)

    rect = QRectF(x1, y1, x2 - x1, y2 - y1)
    if rayon > 0:
        painter.drawRoundedRect(rect, rayon, rayon)
    else:
        painter.drawRect(rect)


def _polygone(
    painter: QPainter, pinceau: QBrush | QColor | str, *points: tuple
) -> None:
    """Remplit un polygone."""
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(pinceau) if isinstance(pinceau, str) else pinceau)
    painter.drawPolygon(QPolygonF([QPointF(x, y) for x, y in points]))


def _trait(
    painter: QPainter, couleur: QColor | str, epaisseur: float, *points: tuple
) -> None:
    """Trace une ligne brisée aux extrémités rondes."""
    painter.setPen(
        QPen(
            QColor(couleur),
            epaisseur,
            Qt.PenStyle.SolidLine,
            Qt.PenCapStyle.RoundCap,
            Qt.PenJoinStyle.RoundJoin,
        )
    )
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawPolyline(QPolygonF([QPointF(x, y) for x, y in points]))


def _disque(
    painter: QPainter,
    pinceau: QBrush | QColor | str,
    x: float,
    y: float,
    rx: float,
    ry: float | None = None,
) -> None:
    """Remplit un disque ou une ellipse."""
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(pinceau) if isinstance(pinceau, str) else pinceau)
    painter.drawEllipse(QPointF(x, y), rx, rx if ry is None else ry)


def _halo(
    painter: QPainter, couleur: QColor | str, x: float, y: float, rayon: float, a: int
) -> None:
    """Lueur ronde qui s'estompe vers les bords."""
    degrade = QRadialGradient(QPointF(x, y), rayon)
    degrade.setColorAt(0.0, _avec_alpha(couleur, a))
    degrade.setColorAt(1.0, _avec_alpha(couleur, 0))
    _disque(painter, QBrush(degrade), x, y, rayon)


def _ajuster_texte(
    texte: str, famille: str, largeur: float, hauteur: float, taille: float
) -> tuple[list[str], QFont, float]:
    """
    Choisit la plus grande police qui tient dans la place donnée.

    Un nom long est coupé en deux lignes si cela permet de l'écrire plus gros.
    Renvoie les lignes, la police et la largeur occupée.
    """
    police = QFont(famille)
    police.setBold(True)
    police.setPixelSize(100)
    mesure = QFontMetricsF(police).horizontalAdvance

    mots = texte.split()
    candidats = [[texte]] + [
        [" ".join(mots[:k]), " ".join(mots[k:])] for k in range(1, len(mots))
    ]

    def corps(lignes: list[str]) -> float:
        plus_longue = max(1.0, max(mesure(ligne) for ligne in lignes))
        return min(taille, 100 * largeur / plus_longue, hauteur / (1.2 * len(lignes)))

    lignes = max(candidats, key=corps)
    pixels = max(1, int(corps(lignes)))
    police.setPixelSize(pixels)

    return lignes, police, max(mesure(ligne) for ligne in lignes) * pixels / 100


def _ecrire(
    painter: QPainter,
    rect: QRectF,
    lignes: list[str],
    police: QFont,
    couleur: QColor | str,
) -> None:
    """Écrit une ou deux lignes centrées dans `rect`."""
    interligne = police.pixelSize() * 1.2
    y = rect.center().y() - interligne * len(lignes) / 2

    painter.setFont(police)
    painter.setPen(QColor(couleur))
    for i, ligne in enumerate(lignes):
        painter.drawText(
            QRectF(rect.left(), y + i * interligne, rect.width(), interligne),
            Qt.AlignmentFlag.AlignCenter | Qt.TextFlag.TextDontClip,
            ligne,
        )


def _ouvrir_repere(
    painter: QPainter, rect: QRectF, y_rail: float | None, largeur: float = LARGEUR
) -> tuple[float, float, float, float]:
    """
    Place le painter dans le repère de la gare, qui remplit tout `rect`.

    Renvoie les bords gauche, droit, haut et bas du rectangle dans ce repère.
    Il faut ensuite appeler `painter.restore()`.
    """
    if y_rail is None:
        y_rail = rect.top() + rect.height() * 0.70

    echelle = min(rect.width() / largeur, max(1.0, y_rail - rect.top()) / HAUTEUR)
    demi = rect.width() / 2 / echelle

    painter.save()
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.setClipRect(rect, Qt.ClipOperation.IntersectClip)
    painter.translate(rect.center().x(), y_rail)
    painter.scale(echelle, echelle)
    painter.translate(-MILIEU, 0.0)

    return (
        MILIEU - demi,
        MILIEU + demi,
        (rect.top() - y_rail) / echelle,
        (rect.bottom() - y_rail) / echelle,
    )


# 2 -- Éléments du décor -------------------------------------------------------


FER = "#7FB2CF"  # charpente peinte en bleu ciel
BRIQUE = "#A94F38"


def _dessiner_paves(
    painter: QPainter, rng: random.Random, x1: float, x2: float, y1: float, y2: float
) -> None:
    """Dessine un sol pavé de grès, vu en perspective."""
    _bloc(
        painter, x1, y1, x2, y2, _vertical(y1, y2, (0.0, "#6E655D"), (1.0, "#857A6E"))
    )

    teintes = [_melanger("#A3978A", "#7E746A", k / 4) for k in range(5)]
    teintes += [QColor("#B09A84"), QColor("#8C7F78")]
    piles = [QPainterPath() for _ in teintes]

    haut, epaisseur = y1 + 1.0, 5.0
    while haut < y2:
        large = epaisseur * 2.5
        x = x1 - rng.uniform(0, large)
        while x < x2:
            long = large * rng.uniform(0.85, 1.15)
            rect = QRectF(x + 0.7, haut + 0.5, long - 1.4, epaisseur - 1.0)
            rng.choice(piles).addRoundedRect(rect, epaisseur * 0.25, epaisseur * 0.25)
            x += long
        haut, epaisseur = haut + epaisseur, epaisseur * 1.085

    painter.setPen(Qt.PenStyle.NoPen)
    for teinte, pile in zip(teintes, piles):
        painter.setBrush(teinte)
        painter.drawPath(pile)


def _dessiner_pigeon(
    painter: QPainter, x: float, y: float, taille: float, sens: int
) -> None:
    """Pigeon posé au sol ; `sens` vaut 1 s'il regarde à droite."""
    painter.save()
    painter.translate(x, y)
    painter.scale(taille * sens, taille)
    gris = "#8D97A6"

    _disque(painter, QColor(30, 20, 16, 70), 0, 0, 7, 1.2)
    for dx in (-1, 1.6):
        _trait(painter, "#C96A5A", 0.8, (dx, -3), (dx + 0.6, 0))
    _polygone(painter, "#5F6877", (-4, -6), (-11.5, -3.4), (-10.6, -1.8), (-3, -3))
    _disque(painter, gris, 0, -5.4, 6, 3.8)
    _polygone(painter, "#6F7A8B", (-6.4, -5.8), (0, -8.2), (3, -5), (-3, -3.4))
    _disque(painter, "#5B8C86", 5, -9, 2.4, 3)
    _disque(painter, gris, 6, -11.4, 2.3)
    _polygone(painter, "#3A3F48", (8, -11.8), (10.6, -10.9), (8, -10.4))
    _disque(painter, "#E3703A", 6.7, -11.8, 0.6)
    painter.restore()


def _dessiner_tonneaux(painter: QPainter, x: float, y: float, echelle: float) -> None:
    """Trois tonneaux cerclés de fer, empilés."""
    painter.save()
    painter.translate(x, y)
    painter.scale(echelle, echelle)
    _disque(painter, QColor(30, 20, 16, 80), 22, 0, 30, 3)

    for xt, base in ((0, 0), (24, 0), (12, -29)):
        x1, x2, y1 = xt, xt + 21, base - 29
        contour = QPainterPath(QPointF(x1 + 2, y1))
        contour.lineTo(x2 - 2, y1)
        contour.quadTo(x2 + 2.4, (y1 + base) / 2, x2 - 2, base)
        contour.lineTo(x1 + 2, base)
        contour.quadTo(x1 - 2.4, (y1 + base) / 2, x1 + 2, y1)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(_colonne(x1, x2, "#A46F3F"))
        painter.drawPath(contour)
        for k in range(1, 5):
            xk = x1 + 21 * k / 5
            _trait(
                painter,
                _avec_alpha("#4A2A14", 120),
                0.7,
                (xk, y1 + 0.6),
                (xk, base - 0.6),
            )
        for dy in (3.4, 9.4, 19.6, 25.6):
            _bloc(
                painter,
                x1 + 0.4,
                y1 + dy - 1.2,
                x2 - 0.4,
                y1 + dy + 1.2,
                _colonne(x1, x2, "#565C63"),
            )
    painter.restore()


def _dessiner_kiosque(painter: QPainter, x: float, y: float, echelle: float) -> None:
    """Kiosque à journaux de bois rouge, coiffé d'un dôme."""
    painter.save()
    painter.translate(x, y)
    painter.scale(echelle, echelle)
    bois = "#7B2F2B"

    _disque(painter, QColor(30, 20, 16, 90), 34, 0, 46, 3.4)
    _bloc(painter, 0, -84, 68, 0, _colonne(0, 68, bois), 1)
    _bloc(
        painter,
        6,
        -78,
        62,
        -34,
        _vertical(-78, -34, (0.0, "#3A1C18"), (1.0, "#6B3A28")),
    )
    _halo(painter, "#FFD48A", 34, -72, 30, 150)

    # Journaux suspendus et rayonnages
    for k, teinte in enumerate(("#F4EAD2", "#E9B94F", "#F4EAD2", "#8FB9C9", "#F4EAD2")):
        xk = 9 + 10.4 * k
        _bloc(painter, xk, -76, xk + 8.4, -62, teinte, 0.4)
        _bloc(painter, xk + 1, -74.6, xk + 7.4, -72.4, "#4A4038")
        for dy in (-70, -68, -66):
            _trait(
                painter, _avec_alpha("#4A4038", 150), 0.6, (xk + 1.4, dy), (xk + 7, dy)
            )
    peau = "#E5B896"
    _polygone(
        painter,
        "#4C6A58",
        (22, -34),
        (24, -46),
        (30, -49),
        (38, -49),
        (44, -46),
        (46, -34),
    )
    _bloc(painter, 32, -52, 36, -48, _assombrir(peau, 0.12))
    _disque(painter, peau, 34, -54.4, 4.6, 5.2)
    _trait(painter, "#6E6A66", 1.8, (31.4, -52), (36.6, -52))
    _polygone(painter, "#3B342F", (28.6, -56), (30, -60.6), (38, -60.6), (40.6, -56))
    _bloc(painter, -4, -35, 72, -30, _pan(-35, -30, "#C9954F"), 1)
    for k in range(6):
        teinte = ("#D9563F", "#F4EAD2", "#3F7E8E", "#E9B94F", "#F4EAD2", "#5D8A56")[k]
        _polygone(
            painter,
            teinte,
            (4 + 10.4 * k, -31),
            (13 + 10.4 * k, -31),
            (12 + 10.4 * k, -37.6),
            (5 + 10.4 * k, -37.6),
        )
    for x1, x2 in ((5, 32), (36, 63)):
        _bloc(painter, x1, -25, x2, -5, _assombrir(bois, 0.25), 0.8)
        _bloc(
            painter, x1 + 2, -23, x2 - 2, -7, _pan(-23, -7, _eclaircir(bois, 0.12)), 0.6
        )
    _bloc(painter, -2, -4, 70, 0, _assombrir(bois, 0.4))

    # Auvent rayé et dôme de zinc
    for k in range(10):
        x1 = -8 + 8.4 * k
        teinte = "#F4EAD2" if k % 2 else "#C8453A"
        _polygone(
            painter,
            teinte,
            (x1 + 4 - 0.4 * k, -92),
            (x1 + 11.6 - 0.4 * k, -92),
            (x1 + 8.4, -80),
            (x1, -80),
        )
        _disque(painter, teinte, x1 + 4.2, -80, 4.2, 3)
    _bloc(painter, -3, -96, 71, -91, _pan(-96, -91, "#5F6B70"), 1)
    dome = QPainterPath(QPointF(4, -96))
    dome.cubicTo(8, -118, 28, -120, 34, -128)
    dome.cubicTo(40, -120, 60, -118, 64, -96)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(_colonne(4, 64, "#7C8C92"))
    painter.drawPath(dome)
    for dx in (-14, 0, 14):
        _trait(
            painter,
            _avec_alpha("#3B464B", 130),
            0.9,
            (34 + dx * 1.3, -96),
            (34 + dx * 0.5, -116),
        )
    _disque(painter, "#D9B45F", 34, -130, 2.6)
    painter.restore()


def _dessiner_banc(painter: QPainter, x: float, y: float) -> None:
    """Banc à lattes de chêne, sur des pieds de fonte ouvragés."""
    fonte = "#34414A"

    _disque(painter, QColor(30, 20, 16, 80), x + 42, y, 48, 2.6)
    for xp in (x + 7, x + 77):
        _trait(
            painter,
            fonte,
            2.4,
            (xp - 6, y),
            (xp - 1, y - 9),
            (xp - 2, y - 18),
            (xp - 4, y - 36),
        )
        _trait(painter, fonte, 2.4, (xp + 6, y), (xp + 1, y - 9))
        _trait(
            painter, fonte, 1.8, (xp - 3, y - 26), (xp + 5, y - 27), (xp + 6, y - 18)
        )
    for dy, epaisseur in ((-36, 4.4), (-30, 4.4), (-24, 4.4), (-17.6, 5)):
        _bloc(
            painter,
            x,
            y + dy,
            x + 84,
            y + dy + epaisseur,
            _pan(y + dy, y + dy + epaisseur, "#B07A45"),
            1.2,
        )


def _dessiner_dame(painter: QPainter, x: float, y: float, echelle: float) -> None:
    """Voyageuse de la Belle Époque, sous son ombrelle."""
    painter.save()
    painter.translate(x, y)
    painter.scale(echelle, echelle)
    robe, peau = "#6D4F86", "#EBC09C"

    _disque(painter, QColor(30, 20, 16, 80), 0, 0, 17, 2.8)
    jupe = QPainterPath(QPointF(-3.6, -28))
    jupe.cubicTo(-7, -20, -12, -8, -15, 0)
    jupe.lineTo(13, 0)
    jupe.cubicTo(10, -10, 6, -20, 3.6, -28)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(_colonne(-14, 14, robe))
    painter.drawPath(jupe)
    for x_bas, x_haut in ((-8.6, -2), (-1, 0), (7, 1.8)):
        _trait(painter, _assombrir(robe, 0.28), 0.9, (x_haut, -26), (x_bas, -1.4))
    _trait(painter, "#F1E3C6", 1.4, (-14.4, -1.6), (12.6, -1.6))
    _polygone(
        painter,
        _pan(-45, -27, robe),
        (-6, -43),
        (-2.6, -45.4),
        (2.6, -45.4),
        (6, -43),
        (3.8, -27.4),
        (-3.8, -27.4),
    )
    _trait(painter, "#F1E3C6", 1.6, (-3.6, -28), (3.6, -28))
    _polygone(painter, "#F7F0E0", (-2, -45.4), (2, -45.4), (0, -37))

    # Bras et ombrelle
    _trait(painter, _eclaircir(robe, 0.12), 3.4, (-5.4, -42), (-8.4, -34), (-3, -30))
    _trait(painter, _eclaircir(robe, 0.12), 3.4, (5.4, -42), (10, -36), (11.4, -41))
    _trait(painter, "#8A5E3B", 1.2, (11, -30), (14.4, -72))
    toile = QPainterPath(QPointF(-7, -61))
    toile.cubicTo(-2, -78, 28, -80, 37, -65)
    for k in range(4):
        x1 = 37 - 11 * k
        toile.quadTo(x1 - 5.5, -69 + k, x1 - 11, -64 + k)
    painter.setBrush(_vertical(-77, -62, (0.0, "#FFF6E4"), (1.0, "#E8C9B8")))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.drawPath(toile)
    for x_bas, y_bas in ((26, -64.4), (15, -63.4), (4, -62.4)):
        _trait(painter, "#C99A8A", 0.8, (15, -76.4), (x_bas, y_bas))
    _disque(painter, "#8A5E3B", 15, -77.4, 1.1)
    _disque(painter, peau, 11.4, -41.6, 1.8)

    # Tête, chignon et grand chapeau fleuri
    _bloc(painter, -1.5, -48.4, 1.5, -44.6, _assombrir(peau, 0.10))
    _disque(painter, "#7A4526", -1.6, -52.6, 5.4, 4.8)
    _disque(painter, peau, 0.6, -51, 4.1, 4.8)
    _disque(painter, _assombrir(robe, 0.15), 0, -55.6, 11, 2.5)
    _disque(painter, robe, 0, -58, 5.8, 3.4)
    for dx, teinte in ((-5, "#E07A6A"), (-1.6, "#F3D98B"), (1.8, "#E07A6A")):
        _disque(painter, teinte, dx, -57.4, 2)
    painter.restore()


def _dessiner_monsieur(painter: QPainter, x: float, y: float, echelle: float) -> None:
    """Monsieur en redingote et haut-de-forme, appuyé sur sa canne."""
    painter.save()
    painter.translate(x, y)
    painter.scale(echelle, echelle)
    drap, peau = "#3B4657", "#E5B896"

    _disque(painter, QColor(30, 20, 16, 80), 1, 0, 14, 2.6)
    for dx in (-3, 3):
        _bloc(painter, dx - 2.3, -22, dx + 2.3, -1.4, "#7D7468")
        _bloc(painter, dx - 2.6, -2.8, dx + 4, 0, "#231F1E", 1)
    _polygone(
        painter,
        _pan(-46, -13, drap),
        (-7, -43),
        (-3.4, -46),
        (3.4, -46),
        (7, -43),
        (6, -29),
        (8.6, -13),
        (-8.6, -13),
        (-6, -29),
    )
    _polygone(painter, "#F7F0E0", (-2.8, -46), (2.8, -46), (0, -36))
    _polygone(painter, "#A33A34", (-2.4, -43.6), (2.4, -43.6), (0, -40.4))
    _trait(painter, _assombrir(drap, 0.4), 0.9, (0, -36), (0, -13.6))
    _trait(painter, _eclaircir(drap, 0.12), 3.6, (-6.4, -42), (-9.4, -33), (-8, -24))
    _trait(painter, _eclaircir(drap, 0.12), 3.6, (6.4, -42), (10, -34), (11.6, -27))
    _trait(painter, "#5C3A22", 1.4, (12, -27), (14.4, 0))
    _disque(painter, "#D9B45F", 12, -28, 1.7)
    for xm, ym in ((-8, -22.6), (11.6, -25.6)):
        _disque(painter, peau, xm, ym, 1.8)
    _bloc(painter, -1.7, -49, 1.7, -45, _assombrir(peau, 0.12))
    _disque(painter, peau, 0, -52, 4.5, 5.1)
    _trait(painter, "#5B4230", 1.7, (-3.4, -49.4), (0, -50.4), (3.4, -49.4))
    _bloc(painter, -5, -68, 5, -55.4, _colonne(-5, 5, "#2B2E38"), 0.8)
    _trait(painter, "#A33A34", 1.8, (-4.6, -57.4), (4.6, -57.4))
    _trait(painter, "#2B2E38", 2, (-8, -55.4), (8, -55.4))
    painter.restore()


def _dessiner_bagages(painter: QPainter, x: float, y: float, echelle: float) -> None:
    """Diable de porteur, chargé de malles en osier et en cuir."""
    painter.save()
    painter.translate(x, y)
    painter.scale(echelle, echelle)
    _disque(painter, QColor(30, 20, 16, 80), 26, 0, 34, 3)

    _trait(painter, "#5C3A22", 2.6, (-6, -58), (2, -2))
    _trait(painter, "#5C3A22", 2.2, (0, -3), (54, -3))
    for x1, bas, large, haut, teinte in (
        (5, -4, 46, 21, "#B98A4E"),
        (8, -25, 38, 15, "#6B3B2A"),
        (12, -40, 26, 11, "#4F6B5C"),
    ):
        x2, y1 = x1 + large, bas - haut
        _bloc(painter, x1, y1, x2, bas, _pan(y1, bas, teinte), 1.6)
        for t in (0.18, 0.82):
            xs = x1 + large * t
            _bloc(painter, xs - 1.5, y1, xs + 1.5, bas, _assombrir(teinte, 0.35))
        _bloc(
            painter,
            (x1 + x2) / 2 - 2,
            y1 + 2,
            (x1 + x2) / 2 + 2,
            y1 + 6,
            "#D9B45F",
            0.6,
        )
    for k in range(1, 7):
        _trait(
            painter, _avec_alpha("#7A5526", 130), 0.7, (5, -4 - 3 * k), (51, -4 - 3 * k)
        )
    _disque(painter, "#3A3F42", 6, -5, 5)
    _disque(painter, "#A98C62", 6, -5, 3)
    painter.restore()


# 3 -- Mur de brique -----------------------------------------------------------


class MurBrique:
    """
    Grand mur de brique rouge, percé d'une arcade de baies en plein cintre.

    Les arcs alternent la brique et la pierre claire. Deux cordons de pierre
    soulignent la naissance des arcs et le haut du mur.
    """

    Y_BAS_BAIE = -146.0

    def __init__(
        self,
        couleur_brique: QColor | str = BRIQUE,
        couleur_pierre: QColor | str = "#EBD9B8",
        couleur_bois: QColor | str = "#6B3524",
    ):
        self.couleur_brique = QColor(couleur_brique)
        self.couleur_pierre = QColor(couleur_pierre)
        self.couleur_bois = QColor(couleur_bois)

    def fond(
        self, painter: QPainter, rng: random.Random, x1: float, x2: float, haut: float
    ) -> None:
        """Dessine le mur nu, brique par brique."""
        brique = self.couleur_brique
        _bloc(
            painter,
            x1,
            haut,
            x2,
            Y_PIED,
            _vertical(
                haut,
                Y_PIED,
                (0.0, _assombrir(brique, 0.18)),
                (0.4, brique),
                (1.0, _assombrir(brique, 0.10)),
            ),
        )

        h, large = 6.4, 17.0
        nuances = [
            _eclaircir(brique, 0.10),
            _assombrir(brique, 0.13),
            _melanger(brique, "#C77B4A", 0.4),
        ]
        piles = [QPainterPath() for _ in nuances]
        joints = QPainterPath()
        rang, y = 0, Y_PIED
        while y - h >= haut:
            joints.moveTo(x1, y)
            joints.lineTo(x2, y)
            decalage = large / 2 if rang % 2 else 0.0
            x = MILIEU + math.floor((x1 - MILIEU) / large) * large + decalage
            while x < x2:
                joints.moveTo(x, y)
                joints.lineTo(x, y - h)
                if rng.random() < 0.34:
                    rng.choice(piles).addRect(
                        QRectF(x + 0.5, y - h + 0.5, large - 1, h - 1)
                    )
                x += large
            rang, y = rang + 1, y - h

        painter.setPen(Qt.PenStyle.NoPen)
        for nuance, pile in zip(nuances, piles):
            painter.setBrush(nuance)
            painter.drawPath(pile)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(_avec_alpha(_melanger(brique, "#F2D9C0", 0.45), 120), 0.7))
        painter.drawPath(joints)

    def cordon(
        self, painter: QPainter, x1: float, x2: float, y: float, haut: float = 7.0
    ) -> None:
        """Bandeau de pierre, au-dessus d'un rang de briques en dents de scie."""
        _bloc(painter, x1, y, x2, y + haut, _pan(y, y + haut, self.couleur_pierre))
        _bloc(
            painter,
            x1,
            y + haut,
            x2,
            y + haut + 5,
            _assombrir(self.couleur_brique, 0.42),
        )
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(_eclaircir(self.couleur_brique, 0.10))
        x = MILIEU + math.floor((x1 - MILIEU) / 9) * 9
        while x < x2:
            painter.drawRect(QRectF(x, y + haut, 4.6, 4.4))
            x += 9

    def arc(
        self,
        painter: QPainter,
        x: float,
        y: float,
        r: float,
        epaisseur: float,
        claveaux: int,
    ) -> None:
        """Arc en plein cintre, dont les claveaux alternent deux couleurs."""
        for k in range(claveaux):
            a, b = math.pi * k / claveaux, math.pi * (k + 1) / claveaux
            teinte = (
                _assombrir(self.couleur_pierre, 0.04)
                if k % 2 == 0
                else _assombrir(self.couleur_brique, 0.22)
            )
            exterieur = r + epaisseur
            _polygone(
                painter,
                teinte,
                (x + r * math.cos(a), y - r * math.sin(a)),
                (x + exterieur * math.cos(a), y - exterieur * math.sin(a)),
                (x + exterieur * math.cos(b), y - exterieur * math.sin(b)),
                (x + r * math.cos(b), y - r * math.sin(b)),
            )
        _polygone(
            painter,
            _pan(y - r - epaisseur - 5, y - r + 3, self.couleur_pierre),
            (x - 7, y - r - epaisseur - 4),
            (x + 7, y - r - epaisseur - 4),
            (x + 4.6, y - r + 3),
            (x - 4.6, y - r + 3),
        )

    @staticmethod
    def _contour(x: float, y: float, r: float, bas: float) -> QPainterPath:
        """Contour d'une baie en plein cintre, dont l'arc naît à l'altitude `y`."""
        chemin = QPainterPath(QPointF(x - r, bas))
        chemin.lineTo(x - r, y)
        chemin.arcTo(QRectF(x - r, y - r, 2 * r, 2 * r), 180, -180)
        chemin.lineTo(x + r, bas)
        chemin.closeSubpath()
        return chemin

    def baie(self, painter: QPainter, x: float, r: float, y: float) -> None:
        """Haute fenêtre à petits carreaux, dont l'arc naît à l'altitude `y`."""
        bas = self.Y_BAS_BAIE

        # Piédroits de pierre, en harpe
        rangs = int((bas - y) / 11)
        for k in range(rangs):
            y1 = bas - 11 * (k + 1)
            deborde = 13 if k % 2 else 8
            for cote in (-1, 1):
                xa, xb = sorted((x + cote * r, x + cote * (r + deborde)))
                _bloc(
                    painter,
                    xa,
                    y1 + 0.5,
                    xb,
                    y1 + 10.5,
                    _pan(y1, y1 + 11, self.couleur_pierre),
                    0.6,
                )
        self.arc(painter, x, y, r, 14, 17)

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#4A3A34"))
        painter.drawPath(self._contour(x, y, r, bas))
        painter.setBrush(
            _vertical(y - r, bas, (0.0, "#B9DDEB"), (0.6, "#E4F1EE"), (1.0, "#FBF0D4"))
        )
        painter.drawPath(self._contour(x, y, r - 3.4, bas - 3))

        painter.save()
        painter.setClipPath(
            self._contour(x, y, r - 3.4, bas - 3), Qt.ClipOperation.IntersectClip
        )
        reflet = _avec_alpha("#FFFFFF", 90)
        _polygone(
            painter,
            reflet,
            (x - r, bas - 20),
            (x + r * 0.5, y - r),
            (x + r * 0.8, y - r),
            (x - r, bas + 6),
        )
        fer = QColor("#3E5668")
        for k in range(1, 6):
            xk = x - r + 2 * r * k / 6
            _trait(
                painter,
                fer,
                2.2 if k == 3 else 1.1,
                (xk, y if k != 3 else y - r),
                (xk, bas),
            )
        for y_barre in range(round(y), round(bas), 17):
            _trait(
                painter,
                fer,
                2.2 if y_barre == round(y) else 1.1,
                (x - r, y_barre),
                (x + r, y_barre),
            )
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(fer, 1.4))
        painter.drawEllipse(QPointF(x, y), r * 0.5, r * 0.5)
        for k in (1, 2, 4, 5):
            a = math.pi * k / 6
            _trait(
                painter,
                fer,
                1.1,
                (x + r * 0.5 * math.cos(a), y - r * 0.5 * math.sin(a)),
                (x + r * math.cos(a), y - r * math.sin(a)),
            )
        painter.restore()

        _bloc(
            painter,
            x - r - 12,
            bas,
            x + r + 12,
            bas + 6,
            _pan(bas, bas + 6, self.couleur_pierre),
            0.8,
        )

    def porte(self, painter: QPainter, x: float, demi: float, ouverte: bool) -> None:
        """Porte à deux battants vitrés, sous un linteau de pierre."""
        haut = -128.0
        _bloc(
            painter,
            x - demi - 8,
            haut - 8,
            x + demi + 8,
            Y_PIED,
            _pan(haut - 8, Y_PIED, self.couleur_pierre),
            1,
        )
        _bloc(
            painter,
            x - demi,
            haut,
            x + demi,
            Y_PIED,
            _vertical(haut, Y_PIED, (0.0, "#FFDFA0"), (1.0, "#D98F4E")),
        )
        if ouverte:
            _bloc(
                painter,
                x - demi,
                haut,
                x + demi,
                Y_PIED,
                _horizontal(
                    x - demi,
                    x + demi,
                    (0.0, QColor(60, 24, 14, 150)),
                    (0.3, QColor(60, 24, 14, 0)),
                    (0.7, QColor(60, 24, 14, 0)),
                    (1.0, QColor(60, 24, 14, 150)),
                ),
            )
            battants = ((x - demi, x - demi + 9), (x + demi - 9, x + demi))
        else:
            battants = ((x - demi, x - 0.7), (x + 0.7, x + demi))

        for x1, x2 in battants:
            _bloc(
                painter, x1, haut, x2, Y_PIED, _colonne(x1, x2, self.couleur_bois), 0.6
            )
            if not ouverte:
                _bloc(
                    painter,
                    x1 + 4,
                    haut + 5,
                    x2 - 4,
                    haut + 40,
                    _vertical(haut, haut + 40, (0.0, "#FFE9BC"), (1.0, "#F1B867")),
                    0.8,
                )
                _trait(
                    painter,
                    self.couleur_bois,
                    1.4,
                    ((x1 + x2) / 2, haut + 5),
                    ((x1 + x2) / 2, haut + 40),
                )
                _bloc(
                    painter,
                    x1 + 4,
                    haut + 47,
                    x2 - 4,
                    Y_PIED - 6,
                    _assombrir(self.couleur_bois, 0.25),
                    0.8,
                )
                _disque(
                    painter, "#D9B45F", x2 - 3 if x1 < x - 1 else x1 + 3, haut + 45, 1.5
                )

    def affiche(self, painter: QPainter, x: float, numero: int) -> None:
        """Affiche de réclame ancienne, collée au mur entre deux portes."""
        x1, x2, y1, y2 = x - 21, x + 21, -128.0, -72.0
        _bloc(
            painter,
            x1 - 3,
            y1 - 3,
            x2 + 3,
            y2 + 3,
            _pan(y1 - 3, y2 + 3, self.couleur_bois),
            1,
        )
        ciel, sol, sujet = (
            ("#F4C98A", "#3E7F86", "#F7F0E0"),
            ("#F3E6C4", "#6F8F55", "#C8453A"),
            ("#BFDCE0", "#F7F0E0", "#4C6A8C"),
        )[numero % 3]
        _bloc(painter, x1, y1, x2, y2, ciel)
        _bloc(painter, x1, y1 + 36, x2, y2 - 9, sol)
        if numero % 3 == 0:  # paquebot
            _polygone(
                painter,
                "#2B2E38",
                (x - 15, y1 + 32),
                (x + 16, y1 + 32),
                (x + 12, y1 + 40),
                (x - 12, y1 + 40),
            )
            _bloc(painter, x - 9, y1 + 26, x + 9, y1 + 32, sujet)
            for dx in (-5, 3):
                _bloc(painter, x + dx, y1 + 17, x + dx + 4, y1 + 26, "#C8453A")
        elif numero % 3 == 1:  # montgolfière
            _disque(painter, sujet, x + 3, y1 + 16, 10, 11)
            _disque(painter, "#F4C98A", x + 3, y1 + 16, 4, 11)
            _bloc(painter, x + 0.6, y1 + 31, x + 5.4, y1 + 34.6, self.couleur_bois)
        else:  # montagne
            _polygone(
                painter, sujet, (x - 19, y1 + 36), (x - 4, y1 + 12), (x + 14, y1 + 36)
            )
            _polygone(
                painter,
                "#FFFFFF",
                (x - 8.4, y1 + 19),
                (x - 4, y1 + 12),
                (x + 1.4, y1 + 19),
                (x - 3, y1 + 22),
            )
        _bloc(painter, x1, y2 - 10, x2, y2, _assombrir(self.couleur_bois, 0.2))
        for dy, demi in ((-7, 14), (-3.6, 9)):
            _trait(painter, "#F4E3BC", 1.4, (x - demi, y2 + dy), (x + demi, y2 + dy))


# 4 -- Panneaux et signal ------------------------------------------------------


class PanneauEmaille:
    """
    Plaques d'émail suspendues à une poutrelle : le nom, puis la progression.

    Elles gardent la même hauteur ; la plus grande s'adapte à la longueur du
    nom, qui passe sur deux lignes si besoin.
    """

    Y_HAUT, Y_BAS = -201.0, -144.0
    LARGEUR_MIN, LARGEUR_MAX = 150.0, 300.0
    LARGEUR_PROGRESSION = 86.0

    def __init__(
        self,
        couleur_fond: QColor | str = "#FBF3DF",
        couleur_bord: QColor | str = "#8E2430",
    ):
        self.couleur_fond = QColor(couleur_fond)
        self.couleur_bord = QColor(couleur_bord)

    def _plaque(
        self, painter: QPainter, rect: QRectF, lignes: list, police: QFont
    ) -> None:
        """Plaque bombée, à liseré rouge et coins vissés."""
        x1, y1, x2, y2 = rect.left(), rect.top(), rect.right(), rect.bottom()
        _bloc(painter, x1 + 4, y1 + 5, x2 + 4, y2 + 5, QColor(30, 14, 10, 90), 7)
        _bloc(painter, x1, y1, x2, y2, _pan(y1, y2, self.couleur_bord), 7)
        _bloc(painter, x1 + 3, y1 + 3, x2 - 3, y2 - 3, self.couleur_fond, 5)
        _bloc(painter, x1 + 5, y1 + 5, x2 - 5, y2 - 5, self.couleur_bord, 4)
        _bloc(
            painter,
            x1 + 6.6,
            y1 + 6.6,
            x2 - 6.6,
            y2 - 6.6,
            _vertical(
                y1,
                y2,
                (0.0, "#FFFDF6"),
                (0.5, self.couleur_fond),
                (1.0, _assombrir(self.couleur_fond, 0.08)),
            ),
            3,
        )
        for x in (x1 + 11, x2 - 11):
            for y in (y1 + 11, y2 - 11):
                _disque(painter, "#B9A98A", x, y, 1.4)
        _ecrire(painter, rect, lignes, police, _assombrir(self.couleur_bord, 0.25))

    def peindre(
        self,
        painter: QPainter,
        centre: float,
        nom: str,
        progression: str | None,
        y_ferme: float,
    ) -> None:
        """Dessine l'ensemble, centré sur `centre` et pendu à la ferme du toit."""
        haut, bas = self.Y_HAUT, self.Y_BAS
        lignes, police, occupee = _ajuster_texte(
            nom, "Georgia", self.LARGEUR_MAX - 36, 46, 33
        )
        large = max(self.LARGEUR_MIN, min(self.LARGEUR_MAX, occupee + 42))
        total = large + (self.LARGEUR_PROGRESSION + 8 if progression else 0)
        x = centre - total / 2

        plaques = [(QRectF(x, haut, large, bas - haut), lignes, police)]
        if progression:
            lignes, police, _ = _ajuster_texte(
                progression, "Georgia", self.LARGEUR_PROGRESSION - 24, 46, 26
            )
            plaques.append(
                (
                    QRectF(x + large + 8, haut, self.LARGEUR_PROGRESSION, bas - haut),
                    lignes,
                    police,
                )
            )

        # Deux longues tiges et une poutrelle à volutes portent les plaques.
        fer, y_poutre = "#3E5668", haut - 9
        for cote in (-1, 1):
            x_tige = centre + cote * max(74.0, total / 2 - 34)
            _trait(painter, fer, 2.4, (x_tige, y_ferme), (x_tige, y_poutre))
            _disque(painter, fer, x_tige, y_poutre - 5, 3.2)
            x_bout = centre + cote * (total / 2 + 6)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(QPen(QColor(fer), 2.0))
            painter.drawEllipse(QPointF(x_bout, y_poutre), 4.4, 4.4)
        _bloc(
            painter,
            x - 2,
            y_poutre - 2.4,
            x + total + 2,
            y_poutre + 2.4,
            _pan(y_poutre - 3, y_poutre + 3, fer),
            1,
        )

        for rect, lignes, police in plaques:
            for x_anneau in (rect.left() + 18, rect.right() - 18):
                _trait(painter, fer, 2.0, (x_anneau, y_poutre), (x_anneau, haut + 2))
            self._plaque(painter, rect, lignes, police)


class SignalPotence:
    """Signal mécanique : deux lanternes colorées sous une cocarde de tôle."""

    def peindre(self, painter: QPainter, x: float, etat: str) -> None:
        """Dessine le signal ; `etat` vaut « rouge » ou « vert »."""
        pied, fonte = Y_NEZ - 9, "#34414A"

        _disque(painter, QColor(30, 20, 16, 80), x + 2, pied, 12, 2.4)
        _bloc(painter, x - 7, pied - 9, x + 7, pied, _colonne(x - 7, x + 7, fonte), 1.4)
        _bloc(
            painter, x - 2.6, -206, x + 2.6, pied - 9, _colonne(x - 2.6, x + 2.6, fonte)
        )
        for y in (-70, -100):
            _bloc(painter, x - 4, y, x + 4, y + 3, fonte, 1)
        _disque(painter, "#D9B45F", x, -208.5, 3.4)

        # Cible : damier rouge à l'arrêt, disque blanc cerclé de vert sinon
        if etat == "vert":
            _disque(painter, "#F7F0E0", x, -186, 16)
            _disque(painter, "#3C8D5A", x, -186, 13)
            _disque(painter, "#F7F0E0", x, -186, 9)
        else:
            _bloc(painter, x - 15, -201, x + 15, -171, "#F7F0E0", 1.4)
            for dx, dy in ((-13.4, -199.4), (0, -186)):
                _bloc(painter, x + dx, dy, x + dx + 13.4, dy + 13.4, "#C8322B")

        for dx, nom, couleur in ((-10, "rouge", "#FF4B3E"), (10, "vert", "#3FE08A")):
            _trait(painter, fonte, 2, (x, -160), (x + dx, -160))
            _polygone(
                painter, fonte, (x + dx - 8, -157), (x + dx, -164), (x + dx + 8, -157)
            )
            _bloc(
                painter, x + dx - 7, -158, x + dx + 7, -141, _pan(-158, -141, fonte), 2
            )
            if etat == nom:
                _halo(painter, couleur, x + dx, -149.5, 22, 170)
                _disque(painter, couleur, x + dx, -149.5, 5)
                _disque(painter, _avec_alpha("#FFFFFF", 180), x + dx - 1.6, -151.4, 1.6)
            else:
                _disque(painter, _melanger(couleur, "#232B31", 0.75), x + dx, -149.5, 5)


# 5 -- Classe de gare ancienne -------------------------------------------------


class GareAncienne:
    """
    Halle de gare des années 1870 : brique rouge et charpente de fer bleu ciel.

    De grands arcs de fer portent la verrière au-dessus de la voie. La gare
    remplit toute la hauteur de la scène et cache le paysage.

    - `peindre_decor` et `peindre_signaletique` dessinent ce qui se trouve
      derrière le train ;
    - `peindre_avant` dessine le quai de devant et les piliers des deux bouts.
    """

    masque_paysage = True

    # Centres des cinq baies et des piliers qui les séparent
    BAIES = (102.0, 299.75, 497.5, 695.25, 893.0)
    PILIERS = (200.9, 398.6, 596.4, 794.1)
    RAYON = 52.0

    def __init__(
        self,
        couleur_brique: QColor | str = BRIQUE,
        couleur_pierre: QColor | str = "#EBD9B8",
        couleur_fer: QColor | str = FER,
        couleur_quai: QColor | str = "#CDBBA0",
        lampes_allumees: bool = True,
        etat_feu: str = "rouge",
    ):
        self.couleur_brique = QColor(couleur_brique)
        self.couleur_pierre = QColor(couleur_pierre)
        self.couleur_fer = QColor(couleur_fer)
        self.couleur_quai = QColor(couleur_quai)
        self.lampes_allumees = lampes_allumees
        self.etat_feu = etat_feu

        self.mur = MurBrique(self.couleur_brique, self.couleur_pierre)
        self.panneau = PanneauEmaille()
        self.signal = SignalPotence()

    # --------------------------------------------------------------------------
    # Géométrie
    # --------------------------------------------------------------------------

    def largeur_recommandee(self, hauteur_scene: float) -> float:
        """Largeur conseillée pour une scène de cette hauteur."""
        return hauteur_scene * 3.4

    @staticmethod
    def _y_mur(haut: float) -> float:
        """Sommet du mur, sur lequel repose la verrière."""
        return max(haut, -540.0) * 0.82

    # --------------------------------------------------------------------------
    # Verrière
    # --------------------------------------------------------------------------

    def _dessiner_verriere(
        self, painter: QPainter, x1: float, x2: float, haut: float
    ) -> None:
        """Toit de verre, porté par des pannes et des chevrons de fer."""
        bas = self._y_mur(haut)
        fer = _assombrir(self.couleur_fer, 0.12)

        _bloc(
            painter,
            x1,
            haut,
            x2,
            bas,
            _vertical(haut, bas, (0.0, "#8FC7E4"), (0.7, "#D3EAF0"), (1.0, "#F6F1DC")),
        )
        for x, y, r in (
            (0.12, 0.45, 34),
            (0.17, 0.52, 24),
            (0.44, 0.3, 30),
            (0.49, 0.42, 38),
            (0.55, 0.34, 26),
            (0.83, 0.5, 36),
            (0.88, 0.42, 26),
        ):
            _disque(
                painter,
                _avec_alpha("#FFFFFF", 170),
                x1 + (x2 - x1) * x,
                haut + (bas - haut) * y,
                r,
                r * 0.42,
            )

        # Vitres : les chevrons convergent vers le ciel
        rainures = QPainterPath()
        for k in range(-26, 27):
            rainures.moveTo(MILIEU + k * 30, haut)
            rainures.lineTo(MILIEU + k * 38, bas)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(fer, 1.2))
        painter.drawPath(rainures)
        n = max(3, round((bas - haut) / 20))
        for k in range(n):
            y = haut + (bas - haut) * (k / n) ** 0.85
            _trait(painter, fer, 1.8, (x1, y), (x2, y))

    def _dessiner_ferme(
        self, painter: QPainter, x1: float, x2: float, haut: float
    ) -> None:
        """Grande ferme de fer en arc surbaissé, en treillis et rosaces."""
        bas = self._y_mur(haut)
        fer = self.couleur_fer
        demi, fleche = (x2 - x1) / 2, bas - haut - 10
        xc = (x1 + x2) / 2
        epaisseur = max(15.0, min(26.0, fleche * 0.24))

        def point(t: float, marge: float) -> tuple[float, float]:
            """Point de l'arc pour `t` entre -1 et 1, à `marge` sous l'extrados."""
            return xc + demi * t, bas + 34 - (fleche + 34) * (1 - abs(t) ** 2.3) + marge

        # Écoinçons ajourés : montants et cercles entre l'arc et le haut
        for signe in (-1, 1):
            for k in range(1, 6):
                t = signe * (1 - 0.115 * k)
                x, y = point(t, 0)
                if y - haut > 12:
                    _trait(painter, _assombrir(fer, 0.10), 2.2, (x, y), (x, haut))
                    r = min(15.0, (y - haut) * 0.42, demi * 0.045)
                    painter.setPen(QPen(_assombrir(fer, 0.10), 2.0))
                    painter.setBrush(Qt.BrushStyle.NoBrush)
                    x_rond = x + signe * demi * 0.0575
                    painter.drawEllipse(QPointF(x_rond, y - r * 0.4), r, r)
                    painter.drawEllipse(
                        QPointF(x_rond, y - r * 0.4), r * 0.45, r * 0.45
                    )

        # Arc : deux membrures et leur treillis en croix
        pas = 46
        for k in range(pas):
            t1, t2 = -1 + 2 * k / pas, -1 + 2 * (k + 1) / pas
            _trait(
                painter,
                _assombrir(fer, 0.16),
                1.7,
                point(t1, 2),
                point(t2, epaisseur - 2),
            )
            _trait(
                painter,
                _assombrir(fer, 0.16),
                1.7,
                point(t1, epaisseur - 2),
                point(t2, 2),
            )
        for marge, large, teinte in (
            (0, 6.0, _assombrir(fer, 0.28)),
            (-0.8, 3.6, _eclaircir(fer, 0.16)),
            (epaisseur, 7.0, _assombrir(fer, 0.28)),
            (epaisseur - 0.8, 4.4, _eclaircir(fer, 0.16)),
        ):
            _trait(
                painter, teinte, large, *(point(-1 + k / 40, marge) for k in range(81))
            )

    # --------------------------------------------------------------------------
    # Mur et quais
    # --------------------------------------------------------------------------

    def _dessiner_pilier(
        self, painter: QPainter, x: float, haut: float, demi: float, bas: float
    ) -> None:
        """Pilier de brique à chaînes de pierre, coiffé d'un chapiteau."""
        brique = self.couleur_brique
        ombre = QColor(40, 14, 8, 90)
        _bloc(
            painter,
            x + demi,
            haut,
            x + demi + 7,
            bas,
            _horizontal(
                x + demi, x + demi + 7, (0.0, ombre), (1.0, QColor(40, 14, 8, 0))
            ),
        )
        _bloc(
            painter,
            x - demi,
            haut,
            x + demi,
            bas,
            _horizontal(
                x - demi,
                x + demi,
                (0.0, _assombrir(brique, 0.06)),
                (0.35, _eclaircir(brique, 0.13)),
                (1.0, _assombrir(brique, 0.26)),
            ),
        )

        joints = QPainterPath()
        rang, y = 0, bas
        while y > haut:
            joints.moveTo(x - demi, y)
            joints.lineTo(x + demi, y)
            for dx in (
                (-demi * 0.4, demi * 0.6) if rang % 2 else (-demi * 0.8, demi * 0.15)
            ):
                joints.moveTo(x + dx, y)
                joints.lineTo(x + dx, y - 6.4)
            rang, y = rang + 1, y - 6.4
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(_avec_alpha("#F2D9C0", 80), 0.7))
        painter.drawPath(joints)

        pierre = self.couleur_pierre
        for y in range(round(bas) - 62, round(haut) + 40, -58):
            _bloc(
                painter,
                x - demi - 0.6,
                y,
                x + demi + 0.6,
                y + 9,
                _pan(y, y + 9, pierre),
            )
        for deborde, y1, y2 in ((6, 0, 7), (3.4, 7, 13), (1.2, 13, 24)):
            _bloc(
                painter,
                x - demi - deborde,
                haut + y1,
                x + demi + deborde,
                haut + y2,
                _pan(haut + y1, haut + y2, pierre),
                0.8,
            )
        _bloc(
            painter,
            x - demi - 3,
            bas - 17,
            x + demi + 3,
            bas,
            _pan(bas - 17, bas, _assombrir(pierre, 0.18)),
            0.8,
        )

    def _dessiner_lanterne(self, painter: QPainter, x: float, y: float) -> None:
        """Lanterne à gaz sur une crosse de fer, fixée à un pilier."""
        fonte = "#34414A"
        crosse = QPainterPath(QPointF(x, y + 30))
        crosse.cubicTo(x - 2, y + 10, x + 20, y + 14, x + 20, y + 4)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor(fonte), 2.2))
        painter.drawPath(crosse)
        x += 20
        if self.lampes_allumees:
            _halo(painter, "#FFCB7A", x, y - 10, 46, 140)
        verre = (
            ("#FFF4CF", "#F8BF5E") if self.lampes_allumees else ("#ECEADF", "#B7BEC0")
        )
        cage = ((x - 5, y + 3), (x - 9, y - 18), (x + 9, y - 18), (x + 5, y + 3))
        _polygone(
            painter, _vertical(y - 18, y + 3, (0.0, verre[0]), (1.0, verre[1])), *cage
        )
        _trait(painter, fonte, 1.6, *cage, cage[0])
        _trait(painter, fonte, 1.0, (x, y + 3), (x, y - 18))
        _polygone(painter, fonte, (x - 11.6, y - 17), (x, y - 29), (x + 11.6, y - 17))
        _disque(painter, fonte, x, y - 30, 2)

    def _dessiner_horloge(
        self, painter: QPainter, x: float, y: float, r: float
    ) -> None:
        """Horloge logée dans l'arc central, à l'heure actuelle."""
        pierre = self.couleur_pierre
        _disque(painter, _pan(y - r - 9, y + r + 9, pierre), x, y, r + 7)
        _disque(painter, "#34414A", x, y, r + 3.4)
        _disque(painter, "#D9B45F", x, y, r + 1.6)
        _disque(painter, "#FFFBEF", x, y, r)

        for k in range(60):
            a = k * math.pi / 30
            creux = 0.80 if k % 5 == 0 else 0.92
            _trait(
                painter,
                "#2B2E38",
                2.4 if k % 5 == 0 else 0.7,
                (x + r * creux * math.sin(a), y - r * creux * math.cos(a)),
                (x + r * 0.96 * math.sin(a), y - r * 0.96 * math.cos(a)),
            )

        maintenant = datetime.now()
        heures = maintenant.hour % 12 + maintenant.minute / 60
        for tours, longueur, epaisseur in (
            (heures / 12, 0.50, 3.4),
            (maintenant.minute / 60, 0.78, 2.2),
        ):
            a = 2 * math.pi * tours
            sx, sy = math.sin(a), -math.cos(a)
            _trait(
                painter,
                "#2B2E38",
                epaisseur,
                (x - r * 0.14 * sx, y - r * 0.14 * sy),
                (x + r * longueur * sx, y + r * longueur * sy),
            )
            _disque(
                painter,
                "#2B2E38",
                x + r * longueur * 0.66 * sx,
                y + r * longueur * 0.66 * sy,
                epaisseur * 1.1,
            )
        _disque(painter, "#8E2430", x, y, 3)

    def _dessiner_quai(self, painter: QPainter, x1: float, x2: float) -> None:
        """Quai dallé, au nez de pierre claire et à la face de brique."""
        quai = self.couleur_quai
        _bloc(
            painter,
            x1,
            Y_PIED,
            x2,
            Y_NEZ,
            _vertical(Y_PIED, Y_NEZ, (0.0, _assombrir(quai, 0.26)), (1.0, quai)),
        )
        x = MILIEU + math.floor((x1 - MILIEU) / 34) * 34
        while x < x2 + 60:
            _trait(
                painter,
                _avec_alpha("#6B5A44", 90),
                0.8,
                (MILIEU + (x - MILIEU) * 0.92, Y_PIED),
                (x, Y_NEZ),
            )
            x += 34
        _trait(painter, _avec_alpha("#6B5A44", 90), 0.8, (x1, -42), (x2, -42))

        _bloc(
            painter,
            x1,
            Y_NEZ,
            x2,
            4,
            _pan(Y_NEZ, 4, _assombrir(self.couleur_brique, 0.30)),
        )
        joints = QPainterPath()
        for rang, y in enumerate((-20.0, -13.0, -6.0, 1.0)):
            joints.moveTo(x1, y)
            joints.lineTo(x2, y)
            x = MILIEU + math.floor((x1 - MILIEU) / 17) * 17 + (8.5 if rang % 2 else 0)
            while x < x2:
                joints.moveTo(x, y)
                joints.lineTo(x, y - 7)
                x += 17
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(_avec_alpha("#F2D9C0", 60), 0.7))
        painter.drawPath(joints)
        _bloc(
            painter,
            x1,
            Y_NEZ - 3,
            x2,
            Y_NEZ + 3.4,
            _pan(Y_NEZ - 3, Y_NEZ + 3, _eclaircir(self.couleur_pierre, 0.30)),
        )
        x = MILIEU + math.floor((x1 - MILIEU) / 34) * 34
        while x < x2:
            _trait(painter, "#A8977A", 0.8, (x, Y_NEZ - 2.6), (x, Y_NEZ + 3))
            x += 34

    # --------------------------------------------------------------------------
    # Dessin arrière
    # --------------------------------------------------------------------------

    def peindre_decor(
        self, painter: QPainter, rect: QRectF, y_rail: float | None = None
    ) -> None:
        """
        Dessine tout ce qui ne dépend ni du nom de la gare, ni du feu.

        C'est la partie la plus longue à peindre : l'animation la prépare avant
        que la gare ne soit visible.
        """
        if rect.width() <= 0 or rect.height() <= 0:
            return

        rng = random.Random(21)
        x1, x2, haut, bas = _ouvrir_repere(painter, rect, y_rail)
        y_mur, r = self._y_mur(haut), self.RAYON

        self._dessiner_verriere(painter, x1, x2, haut)
        self.mur.fond(painter, rng, x1, x2, y_mur)
        self.mur.cordon(painter, x1, x2, y_mur, 8)
        self.mur.cordon(painter, x1, x2, -140)

        # Étage : arcade de baies, avec l'horloge au milieu
        y_arc = min(self.mur.Y_BAS_BAIE - 24, y_mur + r + 25)
        for x in self.BAIES:
            self.mur.baie(painter, x, r, y_arc)

        # Rez-de-chaussée : portes, guichets et affiches
        _bloc(
            painter,
            x1,
            Y_PIED - 14,
            x2,
            Y_PIED,
            _pan(Y_PIED - 14, Y_PIED, _assombrir(self.couleur_pierre, 0.22)),
        )
        for k, x in enumerate(self.BAIES):
            self.mur.porte(painter, x, 25, ouverte=k in (1, 4))
        for k, x in enumerate((151, 249, 348, 448, 547, 646, 745, 844)):
            if k % 2 == 0:
                self.mur.affiche(painter, x - 1.5, k // 2)

        for x in self.PILIERS:
            self._dessiner_pilier(painter, x, y_mur + 12, 13, Y_PIED)
            self._dessiner_lanterne(painter, x, -238)

        self._dessiner_horloge(painter, MILIEU, y_arc - 2, r - 15)
        self._dessiner_ferme(painter, x1, x2, haut)
        self._dessiner_quai(painter, x1, x2)

        # Sur le quai du fond
        _dessiner_kiosque(painter, 46, Y_NEZ - 9, 0.92)
        _dessiner_bagages(painter, 150, Y_NEZ - 8, 0.9)
        _dessiner_banc(painter, 230, Y_NEZ - 9)
        _dessiner_monsieur(painter, 376, Y_NEZ - 8, 1.0)
        _dessiner_tonneaux(painter, 432, Y_NEZ - 8, 0.9)
        _dessiner_banc(painter, 610, Y_NEZ - 9)
        _dessiner_dame(painter, 738, Y_NEZ - 8, 1.0)
        _dessiner_bagages(painter, 936, Y_NEZ - 8, 0.8)

        if bas > Y_AVANT:
            _dessiner_paves(painter, rng, x1, x2, Y_AVANT, bas)

        painter.restore()

    def peindre_signaletique(
        self,
        painter: QPainter,
        rect: QRectF,
        nom_pays: str,
        i: int | None = None,
        n: int | None = None,
        y_rail: float | None = None,
    ) -> None:
        """Dessine le nom de la gare, la progression et le feu."""
        if rect.width() <= 0 or rect.height() <= 0:
            return

        progression = f"{i}/{n}" if i is not None and n is not None else None

        _, _, haut, _ = _ouvrir_repere(painter, rect, y_rail)
        self.panneau.peindre(painter, MILIEU, nom_pays, progression, haut + 34)
        self.signal.peindre(painter, 893.0, self.etat_feu)
        painter.restore()

    def peindre_arriere(
        self,
        painter: QPainter,
        rect: QRectF,
        nom_pays: str,
        i: int | None = None,
        n: int | None = None,
        y_rail: float | None = None,
        **kwargs,
    ) -> None:
        """Dessine toute la partie de la gare située derrière le train."""
        self.peindre_decor(painter, rect, y_rail)
        self.peindre_signaletique(painter, rect, nom_pays, i, n, y_rail)

    # --------------------------------------------------------------------------
    # Dessin avant
    # --------------------------------------------------------------------------

    def _dessiner_bord_avant(self, painter: QPainter, x1: float, x2: float) -> None:
        """Bordure de pierre du quai de devant, qui cache le bas du ballast."""
        ombre = _vertical(
            Y_AVANT - 8,
            Y_AVANT,
            (0.0, QColor(20, 12, 8, 0)),
            (1.0, QColor(20, 12, 8, 130)),
        )
        _bloc(painter, x1, Y_AVANT - 8, x2, Y_AVANT, ombre)
        _bloc(
            painter,
            x1,
            Y_AVANT,
            x2,
            Y_AVANT + 13,
            _pan(Y_AVANT, Y_AVANT + 13, _eclaircir(self.couleur_pierre, 0.18)),
        )
        _bloc(
            painter, x1, Y_AVANT + 13, x2, Y_AVANT + 15.4, _avec_alpha("#4A3F36", 170)
        )
        x = MILIEU + math.floor((x1 - MILIEU) / 48) * 48
        while x < x2:
            _trait(
                painter,
                "#A8977A",
                1.0,
                (x, Y_AVANT + 0.8),
                (x + (x - MILIEU) * 0.02, Y_AVANT + 12.6),
            )
            x += 48

    def peindre_avant(
        self,
        painter: QPainter,
        rect: QRectF,
        y_rail: float | None = None,
        **kwargs,
    ) -> None:
        """Dessine le quai de devant et les piliers des deux bouts."""
        if rect.width() <= 0 or rect.height() <= 0:
            return

        x1, x2, haut, bas = _ouvrir_repere(painter, rect, y_rail)

        self._dessiner_bord_avant(painter, x1, x2)
        for x in (x1 + 17, x2 - 17):
            self._dessiner_pilier(painter, x, haut, 16, min(bas, Y_AVANT + 34))

        pied = min(bas, 225.0) - 12
        _dessiner_tonneaux(painter, 62, pied - 4, 1.35)
        _dessiner_dame(painter, 206, pied, 1.5)
        _dessiner_monsieur(painter, 254, pied + 2, 1.5)
        for x, dy, sens in ((392, -8, 1), (424, 2, -1), (452, -16, 1), (590, -4, -1)):
            _dessiner_pigeon(painter, x, pied + dy, 1.35, sens)
        _dessiner_bagages(painter, 742, pied, 1.4)
        _dessiner_tonneaux(painter, 884, pied - 6, 1.35)
        painter.restore()

    # --------------------------------------------------------------------------
    # Dessin complet
    # --------------------------------------------------------------------------

    def peindre(
        self,
        painter: QPainter,
        rect: QRectF,
        nom_pays: str,
        i: int | None = None,
        n: int | None = None,
        y_rail: float | None = None,
        **kwargs,
    ) -> None:
        """
        Dessine la gare entièrement.

        Cette méthode est pratique pour tester la gare seule. Dans la scène
        finale, le train se glisse entre `peindre_arriere` et `peindre_avant`.
        """
        self.peindre_arriere(painter, rect, nom_pays, i, n, y_rail)
        self.peindre_avant(painter, rect, y_rail, **kwargs)
