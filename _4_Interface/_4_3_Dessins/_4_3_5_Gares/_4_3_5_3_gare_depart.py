################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_5_Gares                                       #
# 4.3.5.3 – Classe de création de la gare de départ et d'arrivée               #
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


OR = "#D9B45F"  # dorures et laitons
NUIT = "#1C3155"  # bleu des murs


def _dessiner_damier(
    painter: QPainter,
    x1: float,
    x2: float,
    y1: float,
    y2: float,
    clair: QColor | str,
    fonce: QColor | str,
) -> None:
    """Dessine un sol de marbre en damier, vu en perspective."""
    y_fuite, large = -150.0, 36.0
    loin = 1 / (y1 - y_fuite)
    pas = loin - 1 / (y1 - y_fuite + 10)

    _bloc(
        painter,
        x1,
        y1,
        x2,
        y2,
        _vertical(y1, y2, (0.0, _assombrir(clair, 0.12)), (1.0, clair)),
    )

    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(
        _vertical(y1, y2, (0.0, _eclaircir(fonce, 0.16)), (1.0, QColor(fonce)))
    )

    rang, haut = 0, y1
    while haut < y2:
        bas = y_fuite + 1 / max(1e-4, loin - (rang + 1) * pas)
        t1 = (haut - y_fuite) / (y1 - y_fuite)
        t2 = (bas - y_fuite) / (y1 - y_fuite)
        k = math.floor((x1 - MILIEU) / t1 / large) - 1

        while MILIEU + k * large * t2 < x2:
            if (k + rang) % 2:
                painter.drawPolygon(
                    QPolygonF(
                        [
                            QPointF(MILIEU + k * large * t1, haut),
                            QPointF(MILIEU + (k + 1) * large * t1, haut),
                            QPointF(MILIEU + (k + 1) * large * t2, bas),
                            QPointF(MILIEU + k * large * t2, bas),
                        ]
                    )
                )
            k += 1

        rang, haut = rang + 1, bas


def _dessiner_palmier(
    painter: QPainter, rng: random.Random, x: float, y: float, taille: float
) -> None:
    """Dessine un palmier dans un pot de laiton, posé à l'altitude `y`."""
    painter.save()
    painter.translate(x, y)
    painter.scale(taille / 100, taille / 100)

    _disque(painter, QColor(10, 12, 24, 80), 2, 0, 22, 3.4)
    for dx, penche in ((-3, -5), (0, 1), (3, 6)):
        _trait(painter, "#7A5B3C", 3.2, (dx, -22), (dx + penche, -52))

    # Palmes : une nervure qui retombe et ses folioles, de l'arrière vers l'avant
    for angle, portee, chute, teinte in (
        (-152, 50, 30, "#2C6445"),
        (-28, 50, 30, "#2C6445"),
        (-104, 46, 12, "#2C6445"),
        (-76, 46, 12, "#34754D"),
        (-138, 56, 24, "#3F8A5A"),
        (-42, 56, 24, "#3F8A5A"),
        (-90, 52, 6, "#3F8A5A"),
        (-118, 56, 18, "#56A56C"),
        (-62, 56, 18, "#56A56C"),
    ):
        a = math.radians(angle + rng.uniform(-5, 5))
        nervure = [
            (portee * math.cos(a) * t, -50 + portee * math.sin(a) * t + chute * t * t)
            for t in (k / 11 for k in range(12))
        ]
        folioles = QPainterPath()
        for k in range(2, 12):
            (xa, ya), (xb, yb) = nervure[k - 1], nervure[k]
            sens = math.atan2(yb - ya, xb - xa)
            longueur = 13.5 * math.sin(math.pi * (k / 12) ** 0.75) + 2
            for cote in (-0.85, 0.85):
                folioles.moveTo(xb, yb)
                folioles.lineTo(
                    xb + longueur * math.cos(sens + cote),
                    yb + longueur * math.sin(sens + cote) + 2,
                )
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor(teinte), 2.1))
        painter.drawPath(folioles)
        _trait(painter, _eclaircir(teinte, 0.18), 1.2, *nervure)

    pot = _colonne(-15, 15, "#C39A4A")
    _polygone(painter, pot, (-15, -24), (15, -24), (11, 0), (-11, 0))
    _bloc(painter, -17, -27, 17, -22, _colonne(-17, 17, OR), 1.4)
    _trait(painter, NUIT, 1.6, (-13.6, -15), (13.6, -15))
    painter.restore()


def _dessiner_malles(painter: QPainter, x: float, y: float, echelle: float) -> None:
    """Empile des malles de voyage couvertes d'étiquettes."""
    painter.save()
    painter.translate(x, y)
    painter.scale(echelle, echelle)
    _disque(painter, QColor(10, 12, 24, 80), 26, 0, 32, 3)

    for x1, bas, large, haut, teinte in (
        (0, 0, 50, 20, "#8C4A33"),
        (6, -20, 38, 15, "#3E6B6A"),
        (12, -35, 25, 11, "#B98544"),
    ):
        x2, y1 = x1 + large, bas - haut
        _bloc(painter, x1, y1, x2, bas, _pan(y1, bas, teinte), 1.8)
        _trait(painter, _assombrir(teinte, 0.35), 0.9, (x1, y1 + 5), (x2, y1 + 5))
        for t in (0.2, 0.8):
            xs = x1 + large * t
            _bloc(painter, xs - 1.4, y1, xs + 1.4, bas, _assombrir(teinte, 0.38))
            _bloc(painter, xs - 1.9, y1 + 3.6, xs + 1.9, y1 + 7, OR, 0.6)
        for cx in (x1 + 1.8, x2 - 1.8):
            for cy in (y1 + 1.8, bas - 1.8):
                _disque(painter, OR, cx, cy, 1.5)

    # Étiquettes d'hôtels et de pays traversés
    _disque(painter, "#F3E7C8", 20, -8, 4)
    _disque(painter, "#C8453A", 20, -8, 2.4)
    _polygone(painter, "#7FB6C9", (29, -12), (36, -13), (36.6, -6), (29.6, -5))
    _bloc(painter, 21, -30, 30, -24, "#F0C75A", 0.6)
    _trait(painter, "#8C4A33", 0.9, (22.5, -27), (28.5, -27))
    painter.restore()


def _dessiner_groom(painter: QPainter, x: float, y: float, echelle: float) -> None:
    """Groom en livrée rouge, qui pousse un chariot à bagages doré."""
    painter.save()
    painter.translate(x, y)
    painter.scale(echelle, echelle)
    rouge, peau, noir = "#B7302E", "#C98F66", "#23242C"

    # Chariot : plateau, arceau et roues, puis les bagages
    _disque(painter, QColor(10, 12, 24, 80), 32, 0, 46, 3)
    laiton = _pan(-62, -8, OR)
    for xr in (18, 62):
        _disque(painter, noir, xr, -4, 4)
        _disque(painter, OR, xr, -4, 1.6)
    _dessiner_malles(painter, 16, -10, 0.92)
    arceau = QPainterPath(QPointF(13, -10))
    arceau.lineTo(13, -52)
    arceau.cubicTo(13, -74, 67, -74, 67, -52)
    arceau.lineTo(67, -10)
    painter.setPen(QPen(laiton, 2.2))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawPath(arceau)
    _bloc(painter, 10, -11, 70, -7, laiton, 1)
    _disque(painter, OR, 40, -69.5, 2.2)

    # Groom, bras tendus vers le chariot
    for (x1, y1), (x2, y2), (x3, y3) in (
        ((-6, -24), (-11, -13), (-15, -2)),
        ((-4, -24), (-1, -13), (-3, -2)),
    ):
        _trait(painter, noir, 5, (x1, y1), (x2, y2), (x3, y3))
        _trait(painter, "#111217", 3.2, (x3, y3), (x3 + 4.5, y3 + 0.4))
    veste = ((-9, -42), (1, -44), (2.6, -22), (-10, -22))
    _polygone(painter, _pan(-44, -22, rouge), *veste)
    _trait(painter, OR, 1.1, (-9.6, -23.4), (2.2, -23.4))
    for dy in (-39, -34, -29):
        _disque(painter, OR, 0.4, dy, 0.9)
    _trait(painter, _eclaircir(rouge, 0.12), 4, (-4, -40), (3, -32), (11.5, -33))
    _disque(painter, "#F4F1E8", 12.5, -33, 2)
    _bloc(painter, -5.6, -47, -1.8, -42, _assombrir(peau, 0.15))
    _disque(painter, peau, -3.4, -50.5, 4.6, 5.2)
    _polygone(painter, "#3A2A20", (-8.2, -51), (-7.6, -55), (-4, -55.4), (-5.6, -49))
    _bloc(painter, -8.2, -60, 1.2, -54.6, _pan(-60, -54, rouge), 1.2)
    _trait(painter, OR, 1.1, (-8, -55.2), (1, -55.2))
    painter.restore()


def _dessiner_voyageuse(painter: QPainter, x: float, y: float, echelle: float) -> None:
    """Voyageuse au chapeau cloche, une valise à la main."""
    painter.save()
    painter.translate(x, y)
    painter.scale(echelle, echelle)
    manteau, peau = "#2F7F86", "#EBC09C"

    _disque(painter, QColor(10, 12, 24, 80), 2, 0, 15, 2.6)
    for dx in (-2.6, 2.6):
        _trait(painter, peau, 2.6, (dx, -17), (dx, -4))
        _polygone(
            painter,
            "#5A2230",
            (dx - 1.8, -4),
            (dx + 1.6, -4),
            (dx + 4, 0),
            (dx - 1.8, 0),
        )
    _polygone(
        painter,
        _pan(-46, -14, manteau),
        (-6, -43),
        (-3, -45),
        (3, -45),
        (6, -43),
        (6.4, -30),
        (10, -14),
        (-10, -14),
        (-6.4, -30),
    )
    _trait(painter, _assombrir(manteau, 0.3), 1.6, (-6.4, -29.4), (6.4, -29.4))
    _trait(painter, "#F1E3C6", 4.6, (-4, -44), (0, -41.6), (4, -44))
    for dy in (-36, -24, -19):
        _disque(painter, OR, 0, dy, 0.9)
    _trait(painter, _eclaircir(manteau, 0.10), 3.6, (-6, -41), (-9, -32), (-10, -24))
    _trait(painter, _eclaircir(manteau, 0.10), 3.6, (6, -41), (10.6, -34), (8, -28))
    _disque(painter, peau, 7.6, -27.4, 1.8)

    # Valise tenue à gauche
    _trait(
        painter, "#4A2C1C", 1.1, (-12.6, -20), (-12, -22.6), (-9, -22.6), (-8.4, -20)
    )
    _bloc(painter, -19, -20, -2, -7, _pan(-20, -7, "#B5713C"), 1.4)
    _trait(painter, "#6E4122", 1.0, (-15, -19.6), (-15, -7.4))
    _trait(painter, "#6E4122", 1.0, (-6, -19.6), (-6, -7.4))
    _disque(painter, peau, -10.4, -22.6, 1.8)

    # Tête, cheveux courts et chapeau
    _bloc(painter, -1.6, -48, 1.6, -44, _assombrir(peau, 0.12))
    _disque(painter, "#5B3423", 0, -51, 5.4, 5.6)
    _disque(painter, peau, 0.6, -50.2, 4.2, 4.8)
    chapeau = QPainterPath(QPointF(-7.4, -51.6))
    chapeau.cubicTo(-7, -62, 7, -62, 7.4, -51.6)
    chapeau.quadTo(0, -55.4, -7.4, -51.6)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(_pan(-60, -51, manteau))
    painter.drawPath(chapeau)
    _trait(painter, "#F1E3C6", 1.6, (-6.4, -54.4), (0, -56.8), (6.4, -54.4))
    painter.restore()


def _dessiner_banc(painter: QPainter, x: float, y: float) -> None:
    """Banquette capitonnée, entre deux accoudoirs de laiton."""
    velours = "#8E2A35"

    _disque(painter, QColor(10, 12, 24, 80), x + 44, y, 50, 2.6)
    for xp in (x + 6, x + 82):
        _bloc(painter, xp - 1.6, y - 9, xp + 1.6, y, OR)
    _bloc(painter, x + 2, y - 34, x + 86, y - 12, _pan(y - 34, y - 12, velours), 4)
    for k in range(1, 6):
        xk = x + 2 + 14 * k
        _trait(painter, _assombrir(velours, 0.35), 0.8, (xk, y - 32), (xk, y - 17))
        _disque(painter, OR, xk, y - 24.5, 0.9)
    _bloc(
        painter,
        x,
        y - 17,
        x + 88,
        y - 8,
        _pan(y - 17, y - 8, _eclaircir(velours, 0.10)),
        3,
    )
    for xp in (x - 1, x + 85):
        _bloc(painter, xp, y - 26, xp + 4, y - 7, _colonne(xp, xp + 4, OR), 1.8)


def _dessiner_voyageur(painter: QPainter, x: float, y: float, echelle: float) -> None:
    """Voyageur en imperméable, plongé dans son journal."""
    painter.save()
    painter.translate(x, y)
    painter.scale(echelle, echelle)
    manteau, peau = "#C2A071", "#E5B896"

    _disque(painter, QColor(10, 12, 24, 80), 2, 0, 14, 2.4)
    for dx in (-3.2, 3.2):
        _bloc(painter, dx - 2.4, -16, dx + 2.4, -1.5, "#3B3F50")
        _bloc(painter, dx - 3, -2.8, dx + 3.6, 0, "#241C1A", 1)
    _polygone(
        painter,
        _pan(-46, -12, manteau),
        (-7.4, -43),
        (-3.6, -46),
        (3.6, -46),
        (7.4, -43),
        (8.6, -12),
        (-8.6, -12),
    )
    _trait(painter, _assombrir(manteau, 0.35), 1.6, (-7.6, -28), (7.6, -28))
    _bloc(painter, -1.8, -49, 1.8, -44.6, _assombrir(peau, 0.12))
    _disque(painter, peau, 0, -52.4, 4.6, 5.2)
    _polygone(painter, "#4C4A55", (-5, -55), (-4.2, -62), (4.2, -62), (5, -55))
    _trait(painter, "#4C4A55", 2, (-8.6, -55), (8.6, -55))
    _trait(painter, "#23242C", 1.4, (-4.8, -56.6), (4.8, -56.6))

    # Journal déplié, tenu à deux mains
    for cote in (-1, 1):
        _trait(
            painter,
            _eclaircir(manteau, 0.12),
            3.8,
            (cote * 7, -41),
            (cote * 10.4, -33),
            (cote * 8.4, -36),
        )
        page = ((0, -46), (cote * 12.4, -44.4), (cote * 12.4, -29.6), (0, -31.2))
        _polygone(painter, "#F6F1E4" if cote < 0 else "#E6DFCE", *page)
        for k in range(4):
            _trait(
                painter,
                "#9C978C",
                0.7,
                (cote * 2, -42.6 + 2.8 * k),
                (cote * 10.6, -41.2 + 2.8 * k),
            )
        _disque(painter, peau, cote * 11.6, -34, 1.7)
    painter.restore()


# 3 -- Fresque du planisphère --------------------------------------------------


# Contours simplifiés des terres, en projection Natural Earth : couples « x,y »
# sur une grille large de 1000 unités et orientée vers le bas.
TERRES = (
    "477,125 477,105 494,105 497,101 497,95 488,88 501,85 513,73 520,72 519,63 "
    "526,57 513,58 511,47 538,27 551,23 592,35 592,29 601,32 627,26 639,28 "
    "641,18 657,20 673,12 702,5 725,10 724,14 729,16 761,17 771,23 784,22 "
    "787,18 839,27 869,26 880,28 900,46 890,48 888,54 874,55 883,69 879,81 "
    "864,63 867,49 863,52 853,49 851,54 855,56 826,57 820,68 837,74 844,89 "
    "841,104 831,108 827,116 837,131 832,134 821,116 812,119 810,112 805,119 "
    "809,123 818,124 812,132 822,141 825,153 816,171 803,174 800,179 794,175 "
    "789,180 799,195 801,208 790,217 781,204 775,204 774,213 786,227 789,240 "
    "782,236 772,218 773,206 768,192 759,193 757,182 748,173 738,175 721,194 "
    "721,211 715,218 698,177 693,178 678,162 653,162 662,173 658,183 621,204 "
    "616,188 592,154 592,126 571,126 564,113 560,117 560,127 556,126 548,115 "
    "549,109 533,99 531,102 537,108 548,115 543,115 542,122 540,115 522,102 "
    "508,105 494,126 485,128",
    "125,67 115,68 121,66 124,66 135,61 133,57 127,57 125,52 139,43 135,37 "
    "148,34 146,30 162,24 176,22 212,29 234,24 260,31 276,28 282,32 299,30 "
    "300,23 306,20 315,31 321,26 329,28 325,33 296,45 284,54 286,62 306,68 "
    "306,79 312,76 312,69 321,65 319,57 325,47 343,50 341,55 345,58 354,53 "
    "356,65 367,73 366,77 354,83 340,84 342,88 339,95 348,98 335,104 332,101 "
    "324,103 321,110 311,113 303,129 284,144 283,163 277,148 248,150 239,155 "
    "235,175 242,186 249,185 254,177 264,175 257,192 271,195 268,208 273,215 "
    "280,213 287,217 302,204 312,211 329,210 341,225 357,230 363,245 402,261 "
    "402,274 393,287 389,315 371,325 370,336 358,356 351,356 353,363 349,369 "
    "341,371 341,376 335,378 339,382 332,392 338,399 333,408 336,412 331,413 "
    "331,417 324,414 312,395 317,388 309,365 312,353 308,304 290,290 275,264 "
    "278,242 286,233 283,217 279,216 276,221 263,213 258,202 240,192 232,193 "
    "217,186 205,155 199,154 202,171 192,155 195,153 191,137 184,133 182,115 "
    "194,89 199,88 191,80 190,59 166,51 150,55 144,59",
    "452,197 456,187 454,174 486,129 495,131 525,124 529,125 527,136 550,146 "
    "557,138 577,145 591,143 591,157 602,183 619,209 624,211 642,206 633,230 "
    "609,259 612,292 595,308 596,322 573,351 552,357 548,355 532,303 538,280 "
    "533,259 525,248 527,232 517,231 510,224 479,230 465,221",
    "802,355 806,347 804,329 810,315 830,307 847,289 855,292 865,280 877,283 "
    "873,293 885,301 894,279 900,292 900,305 905,310 912,326 910,337 888,365 "
    "876,371 863,367 863,360 854,356 853,349 847,346 807,358",
    "360,4 378,0 464,2 454,5 462,13 450,17 455,24 413,38 401,54 391,51 385,42 "
    "384,33 392,27 385,21 385,12 365,9",
    "315,22 335,15 338,19 358,24 359,30 368,35 358,39 357,46 352,48 328,40 "
    "344,33 344,29",
    "864,249 867,246 872,247 875,254 883,249 901,257 917,277 908,277 901,268 "
    "895,274 885,271 882,261 869,258",
    "802,242 824,222 831,227 826,234 831,241 822,256 806,254",
    "617,316 622,296 630,293 636,283 639,294 627,325 620,326",
    "764,226 771,228 788,243 794,254 793,263 784,257",
    "254,25 255,21 268,16 284,16 289,25 260,29",
    "843,134 859,124 860,111 867,131 857,137 853,132",
    "485,63 488,58 493,57 497,69 504,75 503,80 486,84 493,72",
    "325,8 339,0 367,0 346,8",
    "915,392 941,375 945,377 925,392",
    "107,39 120,28 133,36 119,41",
    "830,253 834,241 848,239 846,243 834,244 836,248 843,246 838,251 841,259 "
    "832,263",
    "447,38 465,35 471,39 459,44 450,42",
    "606,20 611,12 635,8 615,17 620,23",
    "242,20 250,14 267,16 246,22",
    "354,90 361,82 365,79 366,79 364,83 370,91 367,94",
)


class FresquePlanisphere:
    """Grande carte du monde dorée, parcourue de lignes de voyage."""

    # Emprise utile des terres sur la grille
    X1, X2, Y1, Y2 = 100.0, 950.0, 0.0, 420.0

    VILLES = {
        "Paris": (497, 86),
        "New York": (322, 106),
        "Rio": (388, 306),
        "Le Cap": (554, 352),
        "Delhi": (708, 158),
        "Tokyo": (860, 128),
        "Sydney": (906, 340),
        "Mexico": (232, 178),
    }
    LIAISONS = (
        ("Paris", "New York", 34),
        ("New York", "Mexico", 14),
        ("New York", "Rio", -30),
        ("Paris", "Le Cap", -46),
        ("Paris", "Delhi", 40),
        ("Delhi", "Tokyo", 26),
        ("Tokyo", "Sydney", -34),
        ("Rio", "Le Cap", 26),
    )

    def __init__(
        self,
        couleur_mer: QColor | str = "#234A74",
        couleur_terre: QColor | str = "#DDB667",
    ):
        self.couleur_mer = QColor(couleur_mer)
        self.couleur_terre = QColor(couleur_terre)
        self.terres = [
            QPolygonF([QPointF(*map(float, p.split(","))) for p in contour.split()])
            for contour in TERRES
        ]

    def _rose_des_vents(self, painter: QPainter, x: float, y: float, r: float) -> None:
        """Rose des vents à huit branches."""
        for k in range(16):
            long = r * (1.0 if k % 4 == 0 else 0.62)
            if k % 2:
                continue
            a = k * math.pi / 8
            for cote, teinte in ((-1, OR), (1, _assombrir(OR, 0.35))):
                b = a + cote * math.pi / 8
                _polygone(
                    painter,
                    teinte,
                    (x, y),
                    (x + long * math.sin(a), y - long * math.cos(a)),
                    (x + r * 0.22 * math.sin(b), y - r * 0.22 * math.cos(b)),
                )
        painter.setPen(QPen(QColor(OR), 0.8))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawEllipse(QPointF(x, y), r * 0.72, r * 0.72)

    def peindre(
        self, painter: QPainter, x1: float, y1: float, x2: float, y2: float
    ) -> None:
        """Dessine la fresque dans un cadre doré donné par ses bords."""
        mer = QRadialGradient(QPointF((x1 + x2) / 2, (y1 + y2) / 2), (x2 - x1) * 0.6)
        mer.setColorAt(0.0, _eclaircir(self.couleur_mer, 0.22))
        mer.setColorAt(1.0, _assombrir(self.couleur_mer, 0.10))

        _bloc(painter, x1 - 6, y1 - 6, x2 + 6, y2 + 6, _pan(y1 - 6, y2 + 6, OR), 2)
        _bloc(painter, x1 - 3, y1 - 3, x2 + 3, y2 + 3, _assombrir(NUIT, 0.35), 1)
        _bloc(painter, x1, y1, x2, y2, QBrush(mer))

        largeur, hauteur = self.X2 - self.X1, self.Y2 - self.Y1
        echelle = min((x2 - x1 - 16) / largeur, (y2 - y1 - 12) / hauteur)

        painter.save()
        painter.setClipRect(
            QRectF(x1, y1, x2 - x1, y2 - y1), Qt.ClipOperation.IntersectClip
        )
        painter.translate((x1 + x2) / 2, (y1 + y2) / 2)
        painter.scale(echelle, echelle)
        painter.translate(-(self.X1 + self.X2) / 2, -(self.Y1 + self.Y2) / 2)

        # Méridiens et parallèles
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(_avec_alpha("#9CC3DC", 60), 1.6))
        for k in range(-12, 13):
            ecart = k * 1000 / 12
            meridien = QPainterPath(QPointF(500 + ecart * 0.62, -120))
            meridien.quadTo(500 + ecart * 1.12, 212, 500 + ecart * 0.62, 545)
            painter.drawPath(meridien)
        for y in range(-60, 520, 68):
            painter.drawLine(QPointF(-600, y), QPointF(1600, y))

        # Terres, posées sur leur ombre
        for dx, teinte in ((5.0, _avec_alpha("#0B1730", 130)), (0.0, None)):
            painter.setPen(Qt.PenStyle.NoPen)
            if teinte is None:
                painter.setPen(QPen(_eclaircir(self.couleur_terre, 0.45), 2.2))
                teinte = _vertical(
                    self.Y1,
                    self.Y2,
                    (0.0, _eclaircir(self.couleur_terre, 0.22)),
                    (1.0, _assombrir(self.couleur_terre, 0.10)),
                )
            painter.setBrush(teinte)
            for terre in self.terres:
                painter.drawPolygon(terre.translated(dx, dx))

        # Lignes de voyage : un arc pointillé entre deux villes
        crayon = QPen(QColor("#FFF6DF"), 2.8)
        crayon.setDashPattern([2.4, 2.0])
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(crayon)
        for depart, arrivee, fleche in self.LIAISONS:
            (xa, ya), (xb, yb) = self.VILLES[depart], self.VILLES[arrivee]
            arc = QPainterPath(QPointF(xa, ya))
            arc.quadTo(
                (xa + xb) / 2 + fleche * 0.4, (ya + yb) / 2 - fleche * 1.6, xb, yb
            )
            painter.drawPath(arc)
        for x, y in self.VILLES.values():
            _disque(painter, "#FFF6DF", x, y, 7)
            _disque(painter, "#C23B32", x, y, 4.6)
        painter.restore()

        # Roses des vents, si la carte laisse de la place sur les côtés
        marge = ((x2 - x1) - largeur * echelle) / 2
        if marge > 34:
            for x in (x1 + marge * 0.52, x2 - marge * 0.52):
                self._rose_des_vents(painter, x, (y1 + y2) / 2, min(26, marge * 0.40))


# 4 -- Tableau, heurtoir et signal ---------------------------------------------


class TableauVolets:
    """
    Tableau d'affichage à volets, comme dans les grandes gares d'autrefois.

    Le nom occupe la partie gauche et la progression la partie droite. Un nom
    long passe sur deux lignes.
    """

    X1, X2 = 208.0, 620.0
    Y1, Y2 = -186.0, -138.0
    X_PROGRESSION = 536.0

    @staticmethod
    def _couper(texte: str) -> list[str]:
        """Coupe un nom long en deux lignes aussi égales que possible."""
        mots = texte.split()
        if len(texte) <= 18 or len(mots) < 2:
            return [texte]

        coupes = [[" ".join(mots[:k]), " ".join(mots[k:])] for k in range(1, len(mots))]
        return min(coupes, key=lambda lignes: max(map(len, lignes)))

    @staticmethod
    def _volets(
        painter: QPainter, zone: QRectF, lignes: list[str], couleur: str
    ) -> None:
        """Remplit `zone` de volets et y centre les lignes."""
        place_y = zone.height() / len(lignes)
        plus_longue = max(1, max(map(len, lignes)))
        large = min(19.0, zone.width() / plus_longue, place_y * 0.68)
        haut = min(place_y - 2.4, large * 1.72)
        colonnes = int(zone.width() / large + 1e-6)

        police = QFont("Segoe UI")
        police.setBold(True)
        police.setPixelSize(100)
        painter.setFont(police)
        taille = min(haut * 0.80, large * 1.12) / 100

        for i, ligne in enumerate(lignes):
            y = zone.top() + place_y * (i + 0.5)
            x0 = zone.center().x() - colonnes * large / 2
            volet = _vertical(
                y - haut / 2,
                y + haut / 2,
                (0.0, "#3B4152"),
                (0.49, "#2A2F3D"),
                (0.51, "#353B4B"),
                (1.0, "#232734"),
            )
            for k in range(colonnes):
                x = x0 + k * large
                _bloc(
                    painter,
                    x + 0.6,
                    y - haut / 2,
                    x + large - 0.6,
                    y + haut / 2,
                    volet,
                    1.2,
                )

            painter.setPen(QColor(couleur))
            debut = (colonnes - len(ligne)) // 2
            for k, lettre in enumerate(ligne):
                painter.save()
                painter.translate(x0 + (debut + k + 0.5) * large, y)
                painter.scale(taille, taille)
                painter.drawText(
                    QRectF(-100, -70, 200, 140),
                    Qt.AlignmentFlag.AlignCenter | Qt.TextFlag.TextDontClip,
                    lettre,
                )
                painter.restore()

            # Charnière, qui coupe chaque lettre en deux
            painter.setPen(QPen(QColor(12, 14, 22, 170), 0.8))
            painter.drawLine(QPointF(x0, y), QPointF(x0 + colonnes * large, y))

    def peindre(self, painter: QPainter, nom: str, progression: str) -> None:
        """Dessine le tableau, qui affiche `nom` et `progression`."""
        x1, x2, y1, y2 = self.X1, self.X2, self.Y1, self.Y2

        _bloc(painter, x1 + 3, y1 + 4, x2 + 4, y2 + 5, QColor(8, 10, 20, 90), 4)
        _bloc(painter, x1, y1, x2, y2, _pan(y1, y2, OR), 4)
        _bloc(painter, x1 + 2.4, y1 + 2.4, x2 - 2.4, y2 - 2.4, "#14161F", 2.6)

        separation = self.X_PROGRESSION
        _bloc(painter, separation - 1, y1 + 5, separation + 1, y2 - 5, OR)
        self._volets(
            painter,
            QRectF(x1 + 7, y1 + 5, separation - x1 - 14, y2 - y1 - 10),
            self._couper(nom.upper()),
            "#FFF4D6",
        )
        self._volets(
            painter,
            QRectF(separation + 7, y1 + 5, x2 - separation - 14, y2 - y1 - 10),
            [progression],
            "#FFD25E",
        )


class Heurtoir:
    """Butoir posé au bout de la voie, tourné vers la droite."""

    def peindre(self, painter: QPainter, x: float) -> None:
        """Dessine le heurtoir, dont la traverse se trouve en `x`."""
        acier = "#4A5568"

        _disque(painter, QColor(10, 12, 24, 90), x - 20, 3, 34, 4)
        for x_pied, x_haut in ((x - 48, x - 6), (x - 24, x - 4)):
            _trait(painter, _assombrir(acier, 0.2), 5.4, (x_pied, 0), (x_haut, -34))
            _trait(painter, _eclaircir(acier, 0.25), 1.4, (x_pied, -1.6), (x_haut, -35))
        _bloc(painter, x - 54, -5, x + 6, 1.5, _pan(-5, 1.5, acier), 1)

        # Traverse rayée et tampons
        _bloc(painter, x - 7, -50, x + 3, 0, _colonne(x - 7, x + 3, "#B8302C"), 1)
        for y in (-46, -34, -22, -10):
            _polygone(
                painter,
                "#F5EFE2",
                (x - 7, y + 4),
                (x + 3, y - 1),
                (x + 3, y + 5),
                (x - 7, y + 10),
            )
        for y in (-40, -26):
            _bloc(painter, x + 3, y - 2, x + 11, y + 2, _pan(y - 2, y + 2, "#8893A5"))
            _bloc(
                painter,
                x + 11,
                y - 6.5,
                x + 14.5,
                y + 6.5,
                _pan(y - 6, y + 6, acier),
                1.4,
            )

        _bloc(painter, x - 5, -58, x + 1, -50, "#23242C", 1)
        _halo(painter, "#FF5A46", x - 2, -56, 13, 150)
        _disque(painter, "#FF6B57", x - 2, -55.6, 2.4)


class SignalTerminus:
    """Signal de sortie en laiton, à deux feux superposés."""

    def peindre(self, painter: QPainter, x: float, etat: str) -> None:
        """Dessine le signal ; `etat` vaut « rouge » ou « vert »."""
        pied = Y_NEZ - 9

        _disque(painter, QColor(10, 12, 24, 80), x + 2, pied, 11, 2.2)
        _bloc(painter, x - 7, pied - 6, x + 7, pied, _colonne(x - 7, x + 7, OR), 1.4)
        _bloc(painter, x - 2.2, -150, x + 2.2, pied - 6, _colonne(x - 2.2, x + 2.2, OR))
        _bloc(painter, x - 11.5, -196, x + 11.5, -148, _pan(-196, -148, OR), 11)
        _bloc(painter, x - 9.6, -194, x + 9.6, -150, "#171A26", 9.4)

        for y, nom, couleur in ((-183, "rouge", "#FF4B3E"), (-161, "vert", "#3FE08A")):
            if etat == nom:
                _halo(painter, couleur, x, y, 24, 170)
                _disque(painter, couleur, x, y, 6.4)
                _disque(painter, _avec_alpha("#FFFFFF", 170), x - 2, y - 2.2, 2)
            else:
                _disque(painter, _melanger(couleur, "#171A26", 0.78), x, y, 6.4)


# 5 -- Classe de gare de départ et d'arrivée -----------------------------------


class GareDepartArrivee:
    """
    Terminus Art déco : bleu nuit, marbre rose et dorures.

    Tout au bout de la voie, un heurtoir et une entrée monumentale ferment le
    hall ; la voie sort de l'autre côté.

    `sens` :
        - 1 : départ, fond du hall à gauche et sortie vers la droite ;
        - -1 : arrivée, dans une gare en miroir. Elle est plus longue, car son
          fond se poursuit jusqu'au bord de l'écran.

    - `peindre_decor` et `peindre_signaletique` dessinent ce qui se trouve
      derrière le train ;
    - `peindre_avant` dessine le quai de devant, les piliers et le heurtoir.
    """

    masque_paysage = True

    LARGEUR_ARRIVEE = 1266.0

    # Pilastres et travées, vus depuis le fond du hall
    PILASTRES = (-122.0, 21.0, 190.0, 638.0, 850.0, 981.0, 1117.0)
    DEMI_PILASTRE = 14.0

    def __init__(
        self,
        sens: int = 1,
        couleur_mur: QColor | str = NUIT,
        couleur_marbre: QColor | str = "#D8A48D",
        couleur_sol: QColor | str = "#F0E5D0",
        couleur_tapis: QColor | str = "#8E2A35",
        lampes_allumees: bool = True,
        etat_feu: str = "rouge",
    ):
        self.sens = 1 if sens >= 0 else -1
        self.couleur_mur = QColor(couleur_mur)
        self.couleur_marbre = QColor(couleur_marbre)
        self.couleur_sol = QColor(couleur_sol)
        self.couleur_tapis = QColor(couleur_tapis)
        self.lampes_allumees = lampes_allumees
        self.etat_feu = etat_feu

        self.fresque = FresquePlanisphere()
        self.tableau = TableauVolets()
        self.heurtoir = Heurtoir()
        self.signal = SignalTerminus()

    # --------------------------------------------------------------------------
    # Géométrie
    # --------------------------------------------------------------------------

    def largeur_recommandee(self, hauteur_scene: float) -> float:
        """Largeur conseillée pour une scène de cette hauteur."""
        return hauteur_scene * 3.4

    def _ouvrir(
        self, painter: QPainter, rect: QRectF, y_rail: float | None
    ) -> tuple[float, float, float, float]:
        """Place le painter dans le repère de la gare et renvoie ses bords."""
        largeur = LARGEUR if self.sens > 0 else self.LARGEUR_ARRIVEE
        return _ouvrir_repere(painter, rect, y_rail, largeur)

    def _retourner(self, painter: QPainter) -> None:
        """Passe au dessin en miroir pour la gare d'arrivée."""
        if self.sens < 0:
            painter.translate(LARGEUR, 0.0)
            painter.scale(-1.0, 1.0)

    def _x(self, x: float) -> float:
        """Abscisse à l'écran d'un point compté depuis le fond du hall."""
        return x if self.sens > 0 else LARGEUR - x

    @staticmethod
    def _y_corniche(haut: float) -> float:
        """Altitude de la corniche, sous le plafond étoilé."""
        return max(haut, -525.0) + 54.0

    # --------------------------------------------------------------------------
    # Hall
    # --------------------------------------------------------------------------

    def _dessiner_plafond(
        self,
        painter: QPainter,
        rng: random.Random,
        bords: tuple[float, float, float, float],
    ) -> None:
        """Voûte bleu nuit semée d'étoiles et de constellations dorées."""
        x1, x2, haut, _ = bords
        bas = self._y_corniche(haut)

        _bloc(
            painter,
            x1,
            haut,
            x2,
            bas,
            _vertical(
                haut, bas, (0.0, "#0E1B3A"), (1.0, _eclaircir(self.couleur_mur, 0.18))
            ),
        )

        for _ in range(round((x2 - x1) * (bas - haut) / 380)):
            x, y = rng.uniform(x1, x2), rng.uniform(haut, bas - 6)
            r = rng.choice((0.5, 0.7, 0.9, 1.3))
            _disque(painter, _avec_alpha("#FFE9AE", rng.randint(110, 240)), x, y, r)

        # Quelques constellations
        dessins = (
            (
                (0, 14),
                (16, 6),
                (32, 12),
                (48, 16),
                (50, 32),
                (74, 34),
                (76, 18),
                (48, 16),
            ),
            ((0, 0), (18, 14), (36, 2), (52, 18), (72, 6)),
            ((0, 24), (14, 8), (30, 20), (30, 38), (8, 40), (0, 24)),
        )
        x, k = x1 + 60, 0
        while x < x2 - 90:
            points = [(x + px, haut + 4 + py * 0.9) for px, py in dessins[k % 3]]
            _trait(painter, _avec_alpha(OR, 150), 0.7, *points)
            for px, py in points:
                _disque(painter, "#FFE9AE", px, py, 1.7)
            x, k = x + 176, k + 1

    def _dessiner_corniche(
        self, painter: QPainter, x1: float, x2: float, y: float
    ) -> None:
        """Corniche dorée à gradins, bordée d'une frise en éventail."""
        _bloc(painter, x1, y - 5, x2, y, _pan(y - 5, y, _eclaircir(OR, 0.15)))
        _bloc(
            painter,
            x1,
            y,
            x2,
            y + 12,
            _pan(y, y + 12, _assombrir(self.couleur_mur, 0.35)),
        )
        _bloc(painter, x1, y + 12, x2, y + 15, _pan(y + 12, y + 15, OR))
        _bloc(
            painter,
            x1,
            y + 15,
            x2,
            y + 23,
            _vertical(
                y + 15,
                y + 23,
                (0.0, QColor(6, 10, 24, 110)),
                (1.0, QColor(6, 10, 24, 0)),
            ),
        )

        painter.setPen(QPen(QColor(OR), 0.9))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        x = x1
        while x < x2:
            for rayon in (3.2, 6.4, 9.6):
                painter.drawArc(
                    QRectF(x + 10 - rayon, y + 11.4 - rayon, 2 * rayon, 2 * rayon),
                    0,
                    180 * 16,
                )
            x += 20

    def _dessiner_pilastre(
        self, painter: QPainter, rng: random.Random, x: float, haut: float, bas: float
    ) -> None:
        """Pilastre de marbre rose cannelé, à base sombre et chapiteau doré."""
        d, marbre = self.DEMI_PILASTRE, self.couleur_marbre

        _bloc(
            painter,
            x + d,
            haut,
            x + d + 6,
            bas,
            _horizontal(
                x + d,
                x + d + 6,
                (0.0, QColor(6, 10, 24, 90)),
                (1.0, QColor(6, 10, 24, 0)),
            ),
        )
        _bloc(
            painter,
            x - d,
            haut,
            x + d,
            bas,
            _horizontal(
                x - d,
                x + d,
                (0.0, _assombrir(marbre, 0.10)),
                (0.35, _eclaircir(marbre, 0.22)),
                (1.0, _assombrir(marbre, 0.20)),
            ),
        )
        for _ in range(int((bas - haut) / 34)):
            y = rng.uniform(haut, bas - 24)
            veine = [(x + rng.uniform(-d, d), y + k * 7) for k in range(3)]
            _trait(painter, _avec_alpha("#FFF1E6", 70), 0.8, *veine)
        for dx in (-7, 0, 7):
            _trait(
                painter,
                _avec_alpha("#6B3B30", 70),
                1.5,
                (x + dx, haut + 34),
                (x + dx, bas - 26),
            )
            _trait(
                painter,
                _avec_alpha("#FFFFFF", 70),
                0.8,
                (x + dx + 1.3, haut + 34),
                (x + dx + 1.3, bas - 26),
            )

        # Chapiteau à gradins
        for k, (demi, y1, y2) in enumerate(
            ((d + 4, 0, 7), (d + 2, 7, 14), (d, 14, 24))
        ):
            _bloc(
                painter,
                x - demi,
                haut + y1,
                x + demi,
                haut + y2,
                _pan(haut + y1, haut + y2, _assombrir(OR, 0.08 * k)),
                0.8,
            )
        for dx in (-9, -4.5, 0, 4.5, 9):
            _trait(
                painter,
                _assombrir(OR, 0.45),
                0.8,
                (x, haut + 24),
                (x + dx, haut + 14.6),
            )

        _bloc(
            painter,
            x - d - 3,
            bas - 16,
            x + d + 3,
            bas,
            _pan(bas - 16, bas, "#23263A"),
            0.8,
        )
        _bloc(painter, x - d - 2, bas - 19, x + d + 2, bas - 16, OR)

    def _dessiner_applique(self, painter: QPainter, x: float, y: float) -> None:
        """Applique en éventail de verre, sur un pilastre."""
        if self.lampes_allumees:
            _halo(painter, "#FFD98C", x, y - 6, 52, 120)
        verre = (
            ("#FFF8DF", "#F7C766") if self.lampes_allumees else ("#E6E4DA", "#B9BDC2")
        )
        for angle in (-52, -26, 0, 26, 52):
            a = math.radians(angle)
            b, c = a - 0.21, a + 0.21
            _polygone(
                painter,
                _vertical(y - 22, y, (0.0, verre[0]), (1.0, verre[1])),
                (x + 3 * math.sin(a), y - 3 * math.cos(a)),
                (x + 20 * math.sin(b), y - 20 * math.cos(b)),
                (x + 23 * math.sin(a), y - 23 * math.cos(a)),
                (x + 20 * math.sin(c), y - 20 * math.cos(c)),
            )
        _polygone(
            painter,
            OR,
            (x - 7, y - 3),
            (x + 7, y - 3),
            (x + 2, y + 10),
            (x - 2, y + 10),
        )

    def _dessiner_fenetre(
        self, painter: QPainter, x1: float, x2: float, haut: float
    ) -> None:
        """Haute verrière en plein cintre, dont les plombs rayonnent."""
        x, r, bas = (x1 + x2) / 2, (x2 - x1) / 2, -104.0
        y_arc = haut + r

        def contour(marge: float) -> QPainterPath:
            chemin = QPainterPath(QPointF(x - r - marge, bas + marge))
            chemin.lineTo(x - r - marge, y_arc)
            chemin.arcTo(
                QRectF(
                    x - r - marge, y_arc - r - marge, 2 * (r + marge), 2 * (r + marge)
                ),
                180,
                -180,
            )
            chemin.lineTo(x + r + marge, bas + marge)
            chemin.closeSubpath()
            return chemin

        painter.setPen(Qt.PenStyle.NoPen)
        for marge, teinte in (
            (9, _pan(haut - 9, bas, self.couleur_marbre)),
            (4, QColor(OR)),
        ):
            painter.setBrush(teinte)
            painter.drawPath(contour(marge))
        painter.setBrush(
            _vertical(haut, bas, (0.0, "#A9D6EC"), (0.55, "#DDF0F3"), (1.0, "#FFF4D2"))
        )
        painter.drawPath(contour(0))

        painter.save()
        painter.setClipPath(contour(0), Qt.ClipOperation.IntersectClip)
        for dx, dy, taille in ((-0.35, 0.42, 1.0), (0.4, 0.75, 0.8), (0.1, 0.2, 0.6)):
            for ex, rayon in ((-0.2, 0.13), (0.0, 0.2), (0.22, 0.14)):
                _disque(
                    painter,
                    _avec_alpha("#FFFFFF", 200),
                    x + (dx + ex * taille) * r,
                    haut + dy * (bas - haut) * 0.6,
                    rayon * taille * r,
                    rayon * taille * r * 0.7,
                )

        plomb = QColor("#8A6A2E")
        for k in range(1, 8):
            a = math.pi * k / 8
            _trait(
                painter,
                plomb,
                1.4,
                (x + r * 0.34 * math.cos(a), y_arc - r * 0.34 * math.sin(a)),
                (x + r * math.cos(a), y_arc - r * math.sin(a)),
            )
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(plomb, 1.4))
        for rayon in (0.34, 0.68):
            painter.drawArc(
                QRectF(x - r * rayon, y_arc - r * rayon, 2 * r * rayon, 2 * r * rayon),
                0,
                180 * 16,
            )
        _trait(painter, plomb, 2.2, (x - r, y_arc), (x + r, y_arc))
        for k in range(1, 6):
            xk = x - r + 2 * r * k / 6
            _trait(painter, plomb, 1.8 if k == 3 else 1.1, (xk, y_arc), (xk, bas))
        for y in range(round(y_arc) + 34, round(bas), 34):
            _trait(painter, plomb, 1.1, (x - r, y), (x + r, y))
        painter.restore()
        _bloc(
            painter,
            x - r - 12,
            bas,
            x + r + 12,
            bas + 7,
            _pan(bas, bas + 7, self.couleur_marbre),
            1,
        )

    def _dessiner_entree(self, painter: QPainter, x: float, haut: float) -> None:
        """Entrée monumentale au fond du hall, surmontée d'un soleil doré."""
        y_porte = -176.0

        # Rayons du soleil, derrière l'horloge
        y_horloge = min(y_porte - 58, (haut + y_porte) / 2 - 8)
        for k in range(24):
            a, long = k * math.pi / 12, (62 if k % 2 else 50)
            _polygone(
                painter,
                _avec_alpha(OR, 235 if k % 2 else 170),
                (x + 30 * math.cos(a - 0.06), y_horloge + 30 * math.sin(a - 0.06)),
                (x + long * math.cos(a), y_horloge + long * math.sin(a)),
                (x + 30 * math.cos(a + 0.06), y_horloge + 30 * math.sin(a + 0.06)),
            )

        # Encadrement à gradins
        for marge, teinte in (
            (20, self.couleur_marbre),
            (13, QColor(OR)),
            (10, QColor("#23263A")),
        ):
            y1 = y_porte - marge * 0.8
            _bloc(
                painter,
                x - 38 - marge,
                y1,
                x + 38 + marge,
                Y_PIED,
                _pan(y1, Y_PIED, teinte),
                1,
            )

        # Imposte en éventail et portes de laiton
        _bloc(painter, x - 38, y_porte, x + 38, -142, "#FFE7A8")
        for k in range(-3, 4):
            _trait(painter, "#7C5A22", 1.3, (x, -142), (x + k * 14, y_porte))
        _bloc(painter, x - 38, -143.5, x + 38, -140.5, OR)
        for x1, x2 in ((x - 38, x - 1), (x + 1, x + 38)):
            _bloc(painter, x1, -140, x2, Y_PIED, _colonne(x1, x2, "#A87F38"), 0.6)
            _bloc(
                painter,
                x1 + 6,
                -133,
                x2 - 6,
                -92,
                _vertical(-133, -92, (0.0, "#FFF1C4"), (1.0, "#F0B95A")),
                1,
            )
            for k in (1, 2):
                _trait(
                    painter,
                    "#7C5A22",
                    1.0,
                    (x1 + 6, -133 + 13.6 * k),
                    (x2 - 6, -133 + 13.6 * k),
                )
            for k in range(3):
                _polygone(
                    painter,
                    _assombrir("#A87F38", 0.25),
                    (x1 + 7, -84 + 10 * k),
                    ((x1 + x2) / 2, -88 + 10 * k),
                    (x2 - 7, -84 + 10 * k),
                    ((x1 + x2) / 2, -80 + 10 * k),
                )
        for dx in (-5, 5):
            _trait(painter, "#FFF1C4", 1.8, (x + dx, -100), (x + dx, -84))

    def _dessiner_horloge(self, painter: QPainter, x: float, haut: float) -> None:
        """Horloge de l'entrée, à l'heure actuelle."""
        y, r = min(-234.0, (haut - 176) / 2 - 8), 32.0

        _disque(painter, _pan(y - r, y + r, OR), x, y, r + 4)
        _disque(painter, "#1A1D2B", x, y, r + 1)
        _disque(painter, "#FFF9EA", x, y, r - 1)
        for k in range(12):
            a, creux = k * math.pi / 6, 0.70 if k % 3 == 0 else 0.80
            _trait(
                painter,
                "#1A1D2B",
                2.4 if k % 3 == 0 else 1.2,
                (x + r * creux * math.sin(a), y - r * creux * math.cos(a)),
                (x + r * 0.88 * math.sin(a), y - r * 0.88 * math.cos(a)),
            )

        maintenant = datetime.now()
        heures = maintenant.hour % 12 + maintenant.minute / 60
        for tours, longueur, epaisseur in (
            (heures / 12, 0.48, 3.2),
            (maintenant.minute / 60, 0.74, 2.0),
        ):
            a = 2 * math.pi * tours
            _trait(
                painter,
                "#1A1D2B",
                epaisseur,
                (x, y),
                (x + r * longueur * math.sin(a), y - r * longueur * math.cos(a)),
            )
        _disque(painter, "#C23B32", x, y, 2.6)

    def _dessiner_affiches(
        self, painter: QPainter, x1: float, x2: float, haut: float
    ) -> None:
        """Affiches de voyage encadrées, tout au fond de la gare d'arrivée."""
        x, demi = (x1 + x2) / 2, 34
        y1 = max(haut + 24, -300.0)
        _bloc(
            painter,
            x - demi - 5,
            y1 - 5,
            x + demi + 5,
            y1 + 107,
            _pan(y1, y1 + 107, OR),
            1.4,
        )
        _bloc(
            painter,
            x - demi,
            y1,
            x + demi,
            y1 + 102,
            _vertical(
                y1,
                y1 + 102,
                (0.0, "#F6C36B"),
                (0.6, "#F2916A"),
                (0.61, "#2E7F8C"),
                (1.0, "#1D5A70"),
            ),
        )
        _disque(painter, "#FFF1C4", x + 9, y1 + 42, 15)
        _polygone(
            painter, "#8C3B4A", (x - demi, y1 + 62), (x - 14, y1 + 30), (x + 4, y1 + 62)
        )
        _polygone(
            painter,
            "#6E2C40",
            (x - 14, y1 + 62),
            (x + 10, y1 + 44),
            (x + demi, y1 + 62),
        )
        _polygone(
            painter,
            "#FFFFFF",
            (x - 8, y1 + 84),
            (x + 16, y1 + 84),
            (x + 11, y1 + 90),
            (x - 4, y1 + 90),
        )
        _polygone(
            painter, "#FFF1C4", (x + 2, y1 + 82), (x + 2, y1 + 60), (x + 15, y1 + 82)
        )

    def _dessiner_quai(self, painter: QPainter, x1: float, x2: float) -> None:
        """Quai de marbre, son nez clair et sa face carrelée de bleu."""
        _bloc(
            painter,
            x1,
            Y_PIED,
            x2,
            Y_NEZ,
            _vertical(
                Y_PIED,
                Y_NEZ,
                (0.0, _assombrir(self.couleur_sol, 0.24)),
                (1.0, _assombrir(self.couleur_sol, 0.06)),
            ),
        )
        x = x1 - (x1 - MILIEU) % 40
        while x < x2 + 60:
            _trait(
                painter,
                _avec_alpha("#7A6A58", 80),
                0.8,
                (MILIEU + (x - MILIEU) * 0.92, Y_PIED),
                (x, Y_NEZ),
            )
            x += 40

        _bloc(
            painter,
            x1,
            Y_NEZ,
            x2,
            4,
            _pan(Y_NEZ, 4, _assombrir(self.couleur_mur, 0.15)),
        )
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(_avec_alpha(OR, 150))
        x = x1 - (x1 - MILIEU) % 26
        while x < x2:
            losange = [(x, -19.5), (x + 6, -14), (x, -8.5), (x - 6, -14)]
            painter.drawPolygon(QPolygonF([QPointF(*p) for p in losange]))
            x += 26
        _bloc(
            painter,
            x1,
            Y_NEZ - 3,
            x2,
            Y_NEZ + 2.4,
            _pan(Y_NEZ - 3, Y_NEZ + 3, "#FBF4E4"),
        )
        _bloc(painter, x1, Y_NEZ + 2.4, x2, Y_NEZ + 4, OR)

    def _dessiner_sol_avant(
        self, painter: QPainter, x1: float, x2: float, bas: float
    ) -> None:
        """Damier de marbre du quai de devant."""
        if bas <= Y_AVANT:
            return

        _dessiner_damier(
            painter,
            x1,
            x2,
            Y_AVANT,
            bas,
            self.couleur_sol,
            _eclaircir(self.couleur_mur, 0.10),
        )

        # Les piliers se reflètent sur le marbre poli
        reflet = _vertical(
            Y_AVANT,
            bas,
            (0.0, _avec_alpha(self.couleur_marbre, 100)),
            (0.8, _avec_alpha(self.couleur_marbre, 0)),
        )
        for x in self.PILASTRES:
            _bloc(painter, x - 16, Y_AVANT, x + 16, bas, reflet)

    def _dessiner_voyageurs_avant(
        self, painter: QPainter, rng: random.Random, bas: float
    ) -> None:
        """Voyageurs, bagages et palmiers du quai de devant."""
        pied = min(bas, 225.0) - 13

        # À l'arrivée, le centre reste libre pour le bouton de retour.
        recul = 0 if self.sens > 0 else 134
        _dessiner_palmier(painter, rng, 66 - recul, pied + 3, 122)
        _dessiner_groom(painter, 178 - recul, pied, 1.42)
        _dessiner_voyageuse(painter, 752, pied + 2, 1.5)
        _dessiner_malles(painter, 798, pied - 6, 1.25)
        _dessiner_palmier(painter, rng, 928, pied + 3, 122)

    def _dessiner_bord_avant(self, painter: QPainter, x1: float, x2: float) -> None:
        """Bord du quai de devant, gardé par des cordons de velours."""
        ombre = _vertical(
            Y_AVANT - 8,
            Y_AVANT,
            (0.0, QColor(10, 12, 24, 0)),
            (1.0, QColor(10, 12, 24, 130)),
        )
        _bloc(painter, x1, Y_AVANT - 8, x2, Y_AVANT, ombre)
        _bloc(
            painter,
            x1,
            Y_AVANT,
            x2,
            Y_AVANT + 12,
            _pan(Y_AVANT, Y_AVANT + 12, "#FBF4E4"),
        )
        _bloc(painter, x1, Y_AVANT + 12, x2, Y_AVANT + 14, OR)

        y = Y_AVANT + 25
        poteaux = [x for x in range(-85, 1100, 95) if x1 + 40 < x < x2 - 40]
        painter.setBrush(Qt.BrushStyle.NoBrush)
        for xa, xb in zip(poteaux, poteaux[1:]):
            cordon = QPainterPath(QPointF(xa, y - 26))
            cordon.quadTo((xa + xb) / 2, y - 6, xb, y - 26)
            painter.setPen(QPen(_assombrir(self.couleur_tapis, 0.20), 4.2))
            painter.drawPath(cordon)
            painter.setPen(QPen(_eclaircir(self.couleur_tapis, 0.22), 1.3))
            painter.drawPath(cordon.translated(0, -1))
        for x in poteaux:
            _disque(painter, QColor(10, 12, 24, 70), x + 2, y + 1, 9, 2.4)
            _disque(painter, _assombrir(OR, 0.12), x, y, 7, 2.2)
            _bloc(painter, x - 1.7, y - 28, x + 1.7, y, _colonne(x - 1.7, x + 1.7, OR))
            _disque(painter, _eclaircir(OR, 0.25), x, y - 30, 3.1)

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

        rng = random.Random(7)
        bords = x1, x2, haut, bas = self._ouvrir(painter, rect, y_rail)
        corniche = self._y_corniche(haut)
        y_mur = corniche + 15

        painter.save()
        self._retourner(painter)
        self._dessiner_plafond(painter, rng, bords)

        # Mur bleu nuit, à panneaux soulignés d'or
        _bloc(
            painter,
            x1,
            corniche,
            x2,
            Y_PIED,
            _vertical(
                corniche,
                Y_PIED,
                (0.0, _assombrir(self.couleur_mur, 0.12)),
                (1.0, _eclaircir(self.couleur_mur, 0.14)),
            ),
        )
        _bloc(
            painter, x1, Y_PIED - 44, x2, Y_PIED, _pan(Y_PIED - 44, Y_PIED, "#23263A")
        )
        _bloc(painter, x1, Y_PIED - 47, x2, Y_PIED - 44, OR)

        travees = [(a + 14, b - 14) for a, b in zip(self.PILASTRES, self.PILASTRES[1:])]
        for k, (a, b) in enumerate(travees):
            if b < x1 or a > x2:
                continue
            if k == 0:
                self._dessiner_affiches(painter, a, b, y_mur)
            elif k == 1:
                self._dessiner_entree(painter, (a + b) / 2, y_mur)
            elif k > 2:
                marge = 25 if k == 3 else 17
                self._dessiner_fenetre(painter, a + marge, b - marge, y_mur + 20)

        self._dessiner_corniche(painter, x1, x2, corniche)
        for x in self.PILASTRES:
            # Les piliers de devant remplacent ceux des deux bords.
            if x1 + 30 < x < x2 - 30:
                self._dessiner_pilastre(painter, rng, x, y_mur, Y_PIED)
                self._dessiner_applique(painter, x, max(y_mur + 78, -270.0))

        self._dessiner_quai(painter, x1, x2)

        # Lumière du jour qui tombe des verrières
        painter.setPen(Qt.PenStyle.NoPen)
        for a, b in travees[3:]:
            rayon = QLinearGradient(0, -200, 0, Y_NEZ)
            rayon.setColorAt(0.0, QColor(255, 240, 196, 62))
            rayon.setColorAt(1.0, QColor(255, 240, 196, 0))
            _polygone(
                painter,
                QBrush(rayon),
                (a + 26, -200),
                (b - 26, -200),
                (b - 150, Y_NEZ),
                (a - 190, Y_NEZ),
            )

        # Sur le quai du fond
        _dessiner_malles(painter, -96, Y_NEZ - 7, 1.0)
        _dessiner_palmier(painter, rng, 44, Y_NEZ - 9, 78)
        _dessiner_banc(painter, 262, Y_NEZ - 10)
        _dessiner_voyageur(painter, 395, Y_NEZ - 9, 1.0)
        _dessiner_malles(painter, 420, Y_NEZ - 9, 0.8)
        _dessiner_banc(painter, 500, Y_NEZ - 10)
        _dessiner_palmier(painter, rng, 638, Y_NEZ - 10, 78)
        _dessiner_banc(painter, 700, Y_NEZ - 10)
        _dessiner_voyageuse(painter, 868, Y_NEZ - 9, 1.0)
        _dessiner_palmier(painter, rng, 955, Y_NEZ - 9, 78)

        self._dessiner_sol_avant(painter, x1, x2, bas)
        painter.restore()

        # La carte et l'horloge ne se dessinent jamais en miroir
        self._dessiner_horloge(painter, self._x(105.5), y_mur)
        a, b = sorted((self._x(travees[2][0] + 14), self._x(travees[2][1] - 14)))
        if TableauVolets.Y1 - 18 - (y_mur + 18) > 50:
            self.fresque.peindre(painter, a, y_mur + 18, b, TableauVolets.Y1 - 16)

        painter.restore()

    def peindre_signaletique(
        self,
        painter: QPainter,
        rect: QRectF,
        nom_pays: str | None = None,
        i: int | None = None,
        n: int | None = None,
        y_rail: float | None = None,
    ) -> None:
        """
        Dessine le tableau d'affichage et le feu.

        Sans nom de pays, le tableau souhaite bon voyage et donne l'heure.
        """
        if rect.width() <= 0 or rect.height() <= 0:
            return

        self._ouvrir(painter, rect, y_rail)

        progression = f"{i}/{n}" if i is not None and n is not None else None
        ecart = 0.0
        if self.sens < 0:  # sous la carte, de l'autre côté du hall
            ecart = LARGEUR - TableauVolets.X1 - TableauVolets.X2
        painter.save()
        painter.translate(ecart, 0.0)
        self.tableau.peindre(
            painter,
            nom_pays or "Bon voyage",
            progression or datetime.now().strftime("%H:%M"),
        )
        painter.restore()

        self.signal.peindre(painter, self._x(915.0), self.etat_feu)
        painter.restore()

    def peindre_arriere(
        self,
        painter: QPainter,
        rect: QRectF,
        nom_pays: str | None = None,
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

    def _dessiner_tete_de_quai(self, painter: QPainter, x1: float, x2: float) -> None:
        """Sol du fond du hall, qui relie les deux quais au bout de la voie."""
        _bloc(
            painter,
            x1,
            Y_NEZ - 3,
            x2,
            Y_AVANT + 12,
            _vertical(
                Y_NEZ,
                Y_AVANT + 12,
                (0.0, _assombrir(self.couleur_sol, 0.10)),
                (1.0, self.couleur_sol),
            ),
        )
        for y in (-12, 14, 40):
            _trait(painter, _avec_alpha("#7A6A58", 80), 0.8, (x1, y), (x2 - 6, y))
        _bloc(painter, x2 - 7, Y_NEZ - 3, x2, Y_AVANT + 12, "#FBF4E4")
        _bloc(painter, x2 - 9, Y_NEZ - 3, x2 - 7, Y_AVANT + 12, OR)
        _bloc(
            painter,
            x2,
            Y_NEZ,
            x2 + 9,
            Y_AVANT,
            _horizontal(
                x2, x2 + 9, (0.0, QColor(10, 12, 24, 130)), (1.0, QColor(10, 12, 24, 0))
            ),
        )

    def _dessiner_message(self, painter: QPainter, haut: float, message: str) -> None:
        """Grande enseigne suspendue au plafond à la fin du voyage."""
        lignes, police, occupee = _ajuster_texte(message, "Segoe UI", 470, 62, 34)
        demi = occupee / 2 + 30
        y1 = self._y_corniche(haut) + 34
        y2 = y1 + 84

        for x in (MILIEU - demi * 0.7, MILIEU + demi * 0.7):
            _trait(painter, OR, 2.2, (x, haut), (x, y1))
        _bloc(
            painter,
            MILIEU - demi + 5,
            y1 + 6,
            MILIEU + demi + 5,
            y2 + 6,
            QColor(6, 10, 24, 100),
            9,
        )
        _bloc(painter, MILIEU - demi, y1, MILIEU + demi, y2, _pan(y1, y2, OR), 9)
        _bloc(painter, MILIEU - demi + 4, y1 + 4, MILIEU + demi - 4, y2 - 4, NUIT, 6)
        _bloc(
            painter,
            MILIEU - demi + 7,
            y1 + 7,
            MILIEU + demi - 7,
            y2 - 7,
            _pan(y1, y2, "#FFF6E0"),
            4,
        )
        _ecrire(
            painter, QRectF(MILIEU - demi, y1, 2 * demi, y2 - y1), lignes, police, NUIT
        )

    def peindre_avant(
        self,
        painter: QPainter,
        rect: QRectF,
        y_rail: float | None = None,
        message_final: str | None = None,
        **kwargs,
    ) -> None:
        """Dessine le quai de devant, les piliers et le bout de la voie."""
        if rect.width() <= 0 or rect.height() <= 0:
            return

        rng = random.Random(3)
        x1, x2, haut, bas = self._ouvrir(painter, rect, y_rail)

        painter.save()
        self._retourner(painter)
        self._dessiner_bord_avant(painter, x1, x2)
        self._dessiner_tete_de_quai(painter, x1, 58.0)
        self.heurtoir.peindre(painter, 98.0)
        for x in (x1 + self.DEMI_PILASTRE + 1, x2 - self.DEMI_PILASTRE - 1):
            self._dessiner_pilastre(painter, rng, x, haut, min(bas, Y_AVANT + 32))
        self._dessiner_voyageurs_avant(painter, rng, bas)
        painter.restore()

        if message_final:
            self._dessiner_message(painter, haut, message_final)

        painter.restore()

    # --------------------------------------------------------------------------
    # Dessin complet
    # --------------------------------------------------------------------------

    def peindre(
        self,
        painter: QPainter,
        rect: QRectF,
        nom_pays: str | None = None,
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
