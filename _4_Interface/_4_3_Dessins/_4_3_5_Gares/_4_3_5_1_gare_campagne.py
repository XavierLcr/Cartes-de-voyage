################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_5_Gares                                       #
# 4.3.5.1 – Classe de création d'une petite gare de campagne                   #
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
HAUTEUR = 330.0
Y_NEZ = -30.0  # bord du quai, côté voie
Y_PIED = -50.0  # fond du quai, au pied des bâtiments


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


def _ouvrir_repere(painter: QPainter, rect: QRectF, y_rail: float | None) -> float:
    """
    Place le painter dans le repère de la gare et renvoie l'échelle.

    Il faut ensuite appeler `painter.restore()`.
    """
    if y_rail is None:
        y_rail = rect.top() + rect.height() * 0.70

    echelle = min(rect.width() / LARGEUR, max(1.0, y_rail - rect.top()) / HAUTEUR)

    painter.save()
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.translate(rect.center().x(), y_rail)
    painter.scale(echelle, echelle)
    painter.translate(-LARGEUR / 2, 0.0)

    return echelle


# 2 -- Éléments du décor -------------------------------------------------------


def _dessiner_feuillage(
    painter: QPainter, rng: random.Random, touffes: list[tuple], couleur: QColor | str
) -> None:
    """Dessine des touffes de feuilles, sombres dessous et claires dessus."""
    for eclat, dx, dy, r in (
        (-0.26, 0.08, 0.16, 1.0),
        (0.0, 0.0, 0.0, 0.92),
        (0.16, -0.22, -0.28, 0.55),
    ):
        teinte = (
            _eclaircir(couleur, eclat) if eclat > 0 else _assombrir(couleur, -eclat)
        )
        for x, y, rayon in touffes:
            _disque(painter, teinte, x + dx * rayon, y + dy * rayon, rayon * r)

    for x, y, rayon in touffes:
        for _ in range(round(rayon * 0.9)):
            a, d = rng.uniform(0, 2 * math.pi), rayon * rng.uniform(0.2, 0.95)
            teinte = _eclaircir(couleur, rng.uniform(0.05, 0.34))
            _disque(
                painter,
                teinte,
                x + d * math.cos(a),
                y + d * math.sin(a) * 0.9,
                1.7,
                1.2,
            )


def _dessiner_herbes(
    painter: QPainter, rng: random.Random, x1: float, x2: float, y: float, taille: float
) -> None:
    """Borde un ouvrage d'herbes folles, piquées de quelques fleurs."""
    x = x1
    while x < x2:
        teinte = _melanger("#4E7F35", "#A8BF62", rng.random())
        haut = taille * rng.uniform(0.5, 1.0)
        penche = rng.uniform(-0.35, 0.35) * taille
        _polygone(painter, teinte, (x - 1.0, y), (x + penche, y - haut), (x + 1.0, y))
        if rng.random() < 0.05:
            fleur = rng.choice(("#D8432F", "#FFFFFF", "#F2CC3E", "#7C8FD6"))
            _disque(painter, fleur, x + penche, y - haut, 1.7)
        x += rng.uniform(1.2, 2.8)


def _dessiner_lampadaire(painter: QPainter, x: float, allume: bool) -> None:
    """Lampadaire de quai en fonte, à lanterne carrée."""
    fonte = "#34463F"
    pied = Y_NEZ - 10

    _disque(painter, QColor(20, 18, 14, 60), x + 3, pied + 0.5, 9, 2)
    _bloc(
        painter, x - 4.5, pied - 12, x + 4.5, pied, _colonne(x - 4.5, x + 4.5, fonte), 1
    )
    _bloc(
        painter,
        x - 3.2,
        pied - 16,
        x + 3.2,
        pied - 12,
        _colonne(x - 3, x + 3, fonte),
        1,
    )
    _bloc(painter, x - 1.7, -150, x + 1.7, pied - 16, _colonne(x - 1.7, x + 1.7, fonte))
    _trait(painter, fonte, 1.6, (x - 9, -140), (x + 9, -140))

    if allume:
        _halo(painter, "#FFD98C", x, -162, 40, 130)
    verre = ("#FFF3C8", "#F6C768") if allume else ("#F2EFDF", "#B9C4BE")
    lanterne = ((x - 5, -151), (x - 8.5, -171), (x + 8.5, -171), (x + 5, -151))
    _polygone(
        painter, _vertical(-171, -151, (0.0, verre[0]), (1.0, verre[1])), *lanterne
    )
    _trait(painter, fonte, 1.4, *lanterne, lanterne[0])
    _trait(painter, fonte, 0.9, (x, -151), (x, -171))
    _polygone(painter, fonte, (x - 11, -170), (x, -181), (x + 11, -170))
    _disque(painter, fonte, x, -182, 1.8)


def _dessiner_chariot(painter: QPainter, x: float) -> None:
    """Chariot à bagages chargé de valises et de bidons de lait."""
    pied = Y_NEZ - 6
    bois, fer = "#8A5E3B", "#3A3F42"

    _disque(painter, QColor(20, 18, 14, 60), x + 32, pied, 34, 2.4)
    for xr in (x + 12, x + 48):
        _disque(painter, fer, xr, pied - 7, 7)
        _disque(painter, "#A98C62", xr, pied - 7, 5)
        for k in range(4):
            c, s = 5 * math.cos(k * math.pi / 4), 5 * math.sin(k * math.pi / 4)
            _trait(painter, fer, 0.9, (xr - c, pied - 7 - s), (xr + c, pied - 7 + s))
    _bloc(
        painter, x, pied - 17, x + 62, pied - 13, _pan(pied - 17, pied - 13, bois), 0.8
    )
    _trait(
        painter, fer, 1.8, (x + 61, pied - 15), (x + 69, pied - 36), (x + 74, pied - 37)
    )

    # Valises de cuir, cerclées de sangles
    for x1, haut, large, teinte in (
        (4, 17, 27, "#9C5B34"),
        (8, 29, 20, "#4F6B5C"),
    ):
        y = pied - haut
        _bloc(painter, x + x1, y - 12, x + x1 + large, y, _pan(y - 12, y, teinte), 1.8)
        for t in (0.25, 0.75):
            xs = x + x1 + large * t
            _trait(painter, _assombrir(teinte, 0.4), 1.4, (xs, y - 12), (xs, y))
        _trait(
            painter,
            _assombrir(teinte, 0.5),
            1.2,
            (x + x1 + large * 0.4, y - 12.4),
            (x + x1 + large * 0.6, y - 12.4),
        )

    for xb in (x + 40, x + 53):
        zinc = _colonne(xb - 5, xb + 5, "#A9B2B5")
        _bloc(painter, xb - 5, pied - 33, xb + 5, pied - 17, zinc, 1.4)
        _polygone(
            painter,
            zinc,
            (xb - 5, pied - 32),
            (xb - 2.6, pied - 38),
            (xb + 2.6, pied - 38),
            (xb + 5, pied - 32),
        )
        _bloc(painter, xb - 3.8, pied - 40.5, xb + 3.8, pied - 38, zinc, 1)


def _dessiner_chef_de_gare(painter: QPainter, x: float) -> None:
    """Chef de gare en uniforme, son drapeau roulé à la main."""
    y = Y_NEZ - 11
    drap, peau = "#27364F", "#E5B896"

    _disque(painter, QColor(20, 18, 14, 65), x + 2, y, 10, 2)
    for dx in (-3.4, 3.4):
        _bloc(
            painter, x + dx - 2.7, y - 24, x + dx + 2.7, y - 1.5, _assombrir(drap, 0.2)
        )
        _bloc(painter, x + dx - 3.3, y - 2.6, x + dx + 3.1, y, "#1B1B1D", 1)

    # Veste à boutons dorés
    _polygone(
        painter,
        _pan(y - 44, y - 20, drap),
        (x - 7.2, y - 42),
        (x - 4, y - 44.5),
        (x + 4, y - 44.5),
        (x + 7.2, y - 42),
        (x + 7.8, y - 20),
        (x - 7.8, y - 20),
    )
    for dy in (-39, -34, -29, -24):
        _disque(painter, "#E3BE5C", x, y + dy, 0.9)
    _trait(
        painter,
        _eclaircir(drap, 0.10),
        3.8,
        (x + 7, y - 40),
        (x + 9.4, y - 31),
        (x + 8, y - 22),
    )
    _disque(painter, peau, x + 8, y - 20.5, 1.9)

    # Bras levé, drapeau roulé
    _trait(
        painter,
        _eclaircir(drap, 0.10),
        3.8,
        (x - 7, y - 40),
        (x - 12, y - 33),
        (x - 14, y - 41),
    )
    _trait(painter, "#8A5E3B", 1.2, (x - 14, y - 38), (x - 16.5, y - 62))
    _trait(painter, "#C8392F", 3.4, (x - 15.2, y - 50), (x - 16.3, y - 60.5))
    _disque(painter, peau, x - 14, y - 42, 1.9)

    # Tête, moustache et casquette rouge
    _bloc(painter, x - 1.8, y - 47, x + 1.8, y - 43, _assombrir(peau, 0.12))
    _disque(painter, peau, x, y - 50.5, 4.7, 5.3)
    _trait(painter, "#6B4A32", 1.5, (x - 2.2, y - 48.5), (x + 2.2, y - 48.5))
    _bloc(
        painter, x - 5.2, y - 59, x + 5.2, y - 54, _pan(y - 59, y - 54, "#C8392F"), 1.8
    )
    _bloc(painter, x - 5.2, y - 55, x + 5.2, y - 53.4, "#1E2430")
    _trait(painter, "#1E2430", 1.3, (x - 6.4, y - 52.9), (x + 2.0, y - 52.9))


# 3 -- Bâtiment de la gare -----------------------------------------------------


class MaisonGare:
    """
    Gare de village : un pavillon à étage entre deux ailes basses.

    Le bâtiment occupe `LARGEUR_MAISON` unités vers la droite et repose sur
    l'altitude `Y_PIED`.
    """

    LARGEUR_MAISON = 372.0

    def __init__(
        self,
        couleur_mur: QColor | str = "#E3B973",
        couleur_toit: QColor | str = "#56636D",
        couleur_pierre: QColor | str = "#EFE4CD",
        couleur_soubassement: QColor | str = "#9A948A",
        couleur_volet: QColor | str = "#3F7266",
        couleur_brique: QColor | str = "#B4623F",
        couleur_vitre: QColor | str = "#9FC0CC",
    ):
        self.couleur_mur = QColor(couleur_mur)
        self.couleur_toit = QColor(couleur_toit)
        self.couleur_pierre = QColor(couleur_pierre)
        self.couleur_soubassement = QColor(couleur_soubassement)
        self.couleur_volet = QColor(couleur_volet)
        self.couleur_brique = QColor(couleur_brique)
        self.couleur_vitre = QColor(couleur_vitre)

    # --------------------------------------------------------------------------
    # Murs et toits
    # --------------------------------------------------------------------------

    def _mur(self, painter: QPainter, x1: float, x2: float, y_haut: float) -> None:
        """Mur enduit, à soubassement de pierre et chaînes d'angle."""
        joint = _assombrir(self.couleur_soubassement, 0.22)

        _bloc(painter, x1, y_haut, x2, Y_PIED, _pan(y_haut, Y_PIED, self.couleur_mur))

        haut = Y_PIED - 17
        _bloc(
            painter,
            x1 - 1,
            haut,
            x2 + 1,
            Y_PIED,
            _pan(haut, Y_PIED, self.couleur_soubassement),
        )
        _trait(painter, joint, 0.7, (x1, haut + 8.5), (x2, haut + 8.5))
        for rang in range(2):
            x = x1 + (9 if rang else 18)
            while x < x2:
                _trait(
                    painter,
                    joint,
                    0.7,
                    (x, haut + 8.5 * rang),
                    (x, haut + 8.5 * (rang + 1)),
                )
                x += 18
        _bloc(painter, x1 - 2, haut - 2.4, x2 + 2, haut, self.couleur_pierre)

        # Pierres d'angle, alternativement longues et courtes
        y, rang = haut - 2.4, 0
        while y - 9 > y_haut:
            large = 10.0 if rang % 2 else 6.5
            for debut in (x1, x2 - large):
                _bloc(
                    painter, debut, y - 8.4, debut + large, y, self.couleur_pierre, 0.6
                )
            y, rang = y - 9, rang + 1

    def _toit(
        self,
        painter: QPainter,
        rng: random.Random,
        bas: tuple[float, float],
        haut: tuple[float, float],
        y_bas: float,
        y_haut: float,
    ) -> None:
        """Pan d'ardoises, avec sa corniche, sa gouttière et son faîtage."""
        contour = QPainterPath(QPointF(bas[0], y_bas))
        contour.lineTo(haut[0], y_haut)
        contour.lineTo(haut[1], y_haut)
        contour.lineTo(bas[1], y_bas)
        contour.closeSubpath()

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(
            _vertical(
                y_haut,
                y_bas,
                (0.0, _eclaircir(self.couleur_toit, 0.20)),
                (1.0, _assombrir(self.couleur_toit, 0.14)),
            )
        )
        painter.drawPath(contour)

        # Rangs d'ardoises, quelques-unes plus claires ou plus sombres
        painter.save()
        painter.setClipPath(contour, Qt.ClipOperation.IntersectClip)
        rangs = max(2, round((y_bas - y_haut) / 5.5))
        pas = (y_bas - y_haut) / rangs
        for rang in range(rangs):
            y = y_haut + rang * pas
            for i in range(int((bas[1] - bas[0]) / 7) + 2):
                if rng.random() < 0.24:
                    x = bas[0] + (i - (0.5 if rang % 2 else 0)) * 7
                    clair = rng.random() < 0.5
                    ton = QColor(255, 255, 255, 26) if clair else QColor(0, 0, 0, 28)
                    _bloc(painter, x, y, x + 6.6, y + pas, ton)
            _trait(
                painter,
                _avec_alpha(_assombrir(self.couleur_toit, 0.45), 120),
                0.7,
                (bas[0], y),
                (bas[1], y),
            )
        painter.restore()

        zinc = "#A7B1B5"
        _trait(painter, zinc, 2.2, (haut[0], y_haut), (haut[1], y_haut))
        _bloc(
            painter,
            bas[0] + 3,
            y_bas,
            bas[1] - 3,
            y_bas + 4.6,
            _pan(y_bas, y_bas + 5, self.couleur_pierre),
        )
        _bloc(
            painter,
            bas[0],
            y_bas - 1.6,
            bas[1],
            y_bas + 1.4,
            _pan(y_bas - 2, y_bas + 2, zinc),
            1.2,
        )

    def _cheminee(
        self, painter: QPainter, x: float, y_bas: float, y_haut: float
    ) -> None:
        """Souche de brique et ses deux mitrons."""
        for dx in (-3.4, 3.4):
            _bloc(
                painter,
                x + dx - 2.2,
                y_haut - 7,
                x + dx + 2.2,
                y_haut,
                _colonne(x + dx - 2, x + dx + 2, "#B8704E"),
                0.8,
            )
        _bloc(
            painter,
            x - 8,
            y_haut,
            x + 8,
            y_bas,
            _horizontal(
                x - 8,
                x + 8,
                (0.0, _eclaircir(self.couleur_brique, 0.12)),
                (1.0, _assombrir(self.couleur_brique, 0.25)),
            ),
        )
        y = y_haut + 6
        while y < y_bas:
            _trait(
                painter,
                _avec_alpha(self.couleur_pierre, 90),
                0.6,
                (x - 7.5, y),
                (x + 7.5, y),
            )
            y += 3.6
        _bloc(
            painter,
            x - 9.6,
            y_haut - 0.5,
            x + 9.6,
            y_haut + 3.4,
            self.couleur_pierre,
            0.6,
        )

    # --------------------------------------------------------------------------
    # Ouvertures
    # --------------------------------------------------------------------------

    @staticmethod
    def _arc(x1: float, y1: float, x2: float, y2: float, fleche: float) -> QPainterPath:
        """Baie dont le haut est cintré ; `fleche` est la hauteur de l'arc."""
        baie = QPainterPath(QPointF(x1, y2))
        baie.lineTo(x1, y1 + fleche)
        baie.quadTo((x1 + x2) / 2, y1 - fleche, x2, y1 + fleche)
        baie.lineTo(x2, y2)
        baie.closeSubpath()
        return baie

    def _baie(
        self,
        painter: QPainter,
        x: float,
        demi: float,
        y1: float,
        y2: float,
        porte: bool = False,
    ) -> None:
        """Fenêtre à petits bois ou porte vitrée, dans son cadre de pierre et brique."""
        fleche = demi * 0.42
        blanc = "#F7F2E6"

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(self.couleur_brique)
        painter.drawPath(
            self._arc(x - demi - 4, y1 - 5, x + demi + 4, y1 + 9, fleche + 1)
        )
        painter.setBrush(self.couleur_pierre)
        painter.drawPath(
            self._arc(x - demi - 3, y1 - 1.5, x + demi + 3, y2, fleche + 0.5)
        )
        _polygone(
            painter,
            _eclaircir(self.couleur_pierre, 0.3),
            (x - 2.6, y1 - 6),
            (x + 2.6, y1 - 6),
            (x + 1.7, y1 + 2.5),
            (x - 1.7, y1 + 2.5),
        )

        vitre = self._arc(x - demi, y1 + 1.5, x + demi, y2, fleche)
        painter.save()
        painter.setClipPath(vitre, Qt.ClipOperation.IntersectClip)
        _bloc(
            painter,
            x - demi,
            y1 - 4,
            x + demi,
            y2,
            _vertical(
                y1,
                y2,
                (0.0, _eclaircir(self.couleur_vitre, 0.30)),
                (0.5, self.couleur_vitre),
                (1.0, _assombrir(self.couleur_vitre, 0.42)),
            ),
        )
        _polygone(
            painter,
            QColor(255, 255, 255, 60),
            (x, y1 - 4),
            (x + demi * 0.7, y1 - 4),
            (x - demi * 0.4, y2),
            (x - demi, y2),
        )

        if porte:
            bas = y2 - (y2 - y1) * 0.36
            _bloc(
                painter, x - demi, bas, x + demi, y2, _pan(bas, y2, self.couleur_volet)
            )
            for cote in (-1, 1):
                xs = sorted((x + cote * 2.6, x + cote * (demi - 2.2)))
                _bloc(
                    painter,
                    xs[0],
                    bas + 4,
                    xs[1],
                    y2 - 4,
                    _assombrir(self.couleur_volet, 0.22),
                    0.8,
                )
        painter.restore()

        cadre = self.couleur_volet if porte else QColor(blanc)
        painter.setPen(QPen(cadre, 2.0))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(vitre)
        _trait(painter, cadre, 1.8, (x, y1 + 1), (x, y2 - 1))
        for t in (0.30, 0.62):
            y = y1 + (y2 - y1) * t
            _trait(painter, cadre, 1.2, (x - demi, y), (x + demi, y))

        if porte:
            _disque(painter, "#E3BE5C", x + 3.2, y2 - (y2 - y1) * 0.40, 1.1)
        else:
            _bloc(
                painter,
                x - demi - 5,
                y2,
                x + demi + 5,
                y2 + 3,
                _pan(y2, y2 + 3, self.couleur_pierre),
                0.6,
            )

    def _volets(
        self, painter: QPainter, x: float, demi: float, y1: float, y2: float
    ) -> None:
        """Paire de volets à lames, rabattus contre le mur."""
        for cote in (-1, 1):
            x1, x2 = sorted((x + cote * (demi + 4), x + cote * (demi + 15)))
            _bloc(painter, x1 + 1, y1 + 5, x2 + 1.6, y2 + 1, QColor(60, 40, 20, 50))
            _bloc(painter, x1, y1 + 4, x2, y2, _pan(y1, y2, self.couleur_volet), 0.6)
            y = y1 + 8
            while y < y2 - 3:
                _trait(
                    painter,
                    _assombrir(self.couleur_volet, 0.28),
                    0.8,
                    (x1 + 2, y),
                    (x2 - 2, y),
                )
                y += 3.2

    @staticmethod
    def _jardiniere(
        painter: QPainter, rng: random.Random, x: float, demi: float, y: float
    ) -> None:
        """Géraniums au bord d'une fenêtre."""
        _bloc(painter, x - demi, y, x + demi, y + 5.4, _pan(y, y + 5, "#8A5E3B"), 0.8)
        for couleur, nombre in (("#4E7F3A", 16), ("#D8432F", 9), ("#F08C7E", 5)):
            for _ in range(nombre):
                _disque(
                    painter,
                    couleur,
                    x + rng.uniform(-demi, demi),
                    y - rng.uniform(-1.5, 4.5),
                    rng.uniform(1.3, 2.1),
                )

    # --------------------------------------------------------------------------
    # Façade
    # --------------------------------------------------------------------------

    def _horloge(self, painter: QPainter, x: float, y: float, r: float) -> None:
        """Cadran émaillé, à l'heure de l'ordinateur."""
        _disque(
            painter, _assombrir(self.couleur_pierre, 0.25), x + 0.6, y + 1.0, r + 2.6
        )
        _disque(painter, "#3A4448", x, y, r + 1.8)
        _disque(painter, "#FFFDF5", x, y, r)
        for k in range(12):
            a = k * math.pi / 6
            c, s = math.sin(a), -math.cos(a)
            debut = 0.66 if k % 3 == 0 else 0.80
            _trait(
                painter,
                "#2A3033",
                1.0,
                (x + c * r * debut, y + s * r * debut),
                (x + c * r * 0.90, y + s * r * 0.90),
            )

        maintenant = datetime.now()
        minute = maintenant.minute / 60
        for tour, longueur, large in (
            ((maintenant.hour % 12 + minute) / 12, 0.50, 1.8),
            (minute, 0.76, 1.2),
        ):
            a = tour * 2 * math.pi
            _trait(
                painter,
                "#20262A",
                large,
                (x, y),
                (x + math.sin(a) * r * longueur, y - math.cos(a) * r * longueur),
            )
        _disque(painter, "#B4412F", x, y, 1.3)

    def _marquise(self, painter: QPainter, x1: float, x2: float) -> None:
        """Marquise de verre et de fonte au-dessus des portes."""
        fonte = _assombrir(self.couleur_volet, 0.35)
        y1, y2 = -137.0, -119.0

        # Consoles contre le mur
        for x in (x1 + 14, (2 * x1 + x2) / 3 + 4, (x1 + 2 * x2) / 3 - 4, x2 - 14):
            console = QPainterPath(QPointF(x, -98))
            console.quadTo(x, y2, x + (8 if x < (x1 + x2) / 2 else -8), y2)
            painter.setPen(QPen(fonte, 1.8))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawPath(console)
            _trait(painter, fonte, 1.8, (x, y2), (x, -98))

        _polygone(
            painter,
            _vertical(
                y1,
                y2,
                (0.0, QColor(214, 232, 236, 225)),
                (1.0, QColor(150, 184, 194, 225)),
            ),
            (x1 + 6, y1),
            (x2 - 6, y1),
            (x2, y2),
            (x1, y2),
        )
        n = round((x2 - x1) / 15)
        for i in range(n + 1):
            t = i / n
            _trait(
                painter,
                fonte,
                1.0,
                (x1 + 6 + (x2 - x1 - 12) * t, y1),
                (x1 + (x2 - x1) * t, y2),
            )
        _trait(painter, fonte, 1.8, (x1 + 6, y1), (x2 - 6, y1))

        # Lambrequin de zinc découpé
        _bloc(painter, x1 - 1, y2 - 1.2, x2 + 1, y2 + 2.4, fonte, 0.6)
        pas = (x2 - x1) / (2 * n)
        for i in range(2 * n):
            _disque(painter, fonte, x1 + (i + 0.5) * pas, y2 + 2.6, pas * 0.44, 2.8)

    def peindre(self, painter: QPainter, x: float) -> None:
        """Dessine le bâtiment, dont le bord gauche est en `x`."""
        rng = random.Random(31)
        painter.save()
        painter.translate(x, 0.0)

        droite = self.LARGEUR_MAISON
        c = droite / 2
        g1, g2 = c - 94, c + 94  # murs du pavillon

        # Ombre au pied du bâtiment
        _bloc(
            painter,
            -6,
            Y_PIED - 2,
            droite + 10,
            Y_PIED + 7,
            _vertical(
                Y_PIED - 2,
                Y_PIED + 7,
                (0.0, QColor(30, 24, 16, 110)),
                (1.0, QColor(30, 24, 16, 0)),
            ),
        )

        # Ailes basses
        for x1, x2, dehors in ((8.0, g1, -1), (g2, droite - 8.0, 1)):
            self._mur(painter, x1, x2, -152)
            milieu = (x1 + x2) / 2
            self._volets(painter, milieu, 13, -118, -76)
            self._baie(painter, milieu, 13, -120, -76)
            if dehors < 0:
                self._toit(painter, rng, (x1 - 8, x2), (x1 + 24, x2), -152, -190)
            else:
                self._toit(painter, rng, (x1, x2 + 8), (x1, x2 - 24), -152, -190)

        # Pavillon central
        self._cheminee(painter, g1 + 54, -258, -290)
        self._cheminee(painter, g2 - 54, -258, -290)
        self._mur(painter, g1, g2, -224)
        self._toit(painter, rng, (g1 - 9, g2 + 9), (g1 + 30, g2 - 30), -224, -266)
        for xe in (g1 + 30, g2 - 30):
            _trait(painter, "#A7B1B5", 1.6, (xe, -266), (xe, -277))
            _disque(painter, "#A7B1B5", xe, -273, 2.2)

        # Bandeau d'étage, puis fenêtres alignées sur celles du bas
        _bloc(
            painter,
            g1 - 1.5,
            -143,
            g2 + 1.5,
            -138.5,
            _pan(-143, -138, self.couleur_pierre),
        )
        for dx in (-59.0, 0.0, 59.0):
            self._volets(painter, c + dx, 11, -206, -166)
            self._baie(painter, c + dx, 11, -208, -166)
            self._jardiniere(painter, rng, c + dx, 15, -164)
            self._baie(
                painter, c + dx, 14, -112, Y_PIED if dx == 0 else -74, porte=dx == 0
            )

        # Fronton de l'horloge
        fronton = (
            (c - 34, -222),
            (c - 34, -232),
            (c, -262),
            (c + 34, -232),
            (c + 34, -222),
        )
        _polygone(painter, _pan(-262, -222, self.couleur_mur), *fronton)
        _trait(painter, self.couleur_pierre, 5.0, *fronton[1:4])
        _trait(painter, "#A7B1B5", 1.8, (c - 37, -232), (c, -265.4), (c + 37, -232))
        _bloc(
            painter,
            c - 37,
            -226,
            c + 37,
            -221,
            _pan(-226, -221, self.couleur_pierre),
            0.6,
        )
        self._horloge(painter, c, -239, 9.6)

        # Enseigne
        _bloc(painter, c - 31, -157.5, c + 31, -144.5, "#23406B", 1.6)
        painter.setPen(QPen(QColor("#F7F2E6"), 0.9))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRoundedRect(QRectF(c - 29.4, -155.9, 58.8, 9.8), 1.0, 1.0)
        lignes, police, _ = _ajuster_texte("GARE", "Georgia", 50, 12, 9.6)
        _ecrire(painter, QRectF(c - 30, -157, 60, 12), lignes, police, "#F7F2E6")

        self._marquise(painter, g1 + 8, g2 - 8)

        # Descentes d'eau, aux angles du pavillon
        for xd in (g1 - 3.4, g2 + 3.4):
            _trait(painter, "#8D989C", 2.2, (xd, -221), (xd, Y_PIED - 3))

        # Rosier grimpant sur l'angle de l'aile gauche
        touffes = [
            (8 + rng.uniform(-6, 9), -54 - k * 7.2, rng.uniform(5.5, 8.5))
            for k in range(13)
        ]
        touffes += [
            (12 + k * 7, -147 + rng.uniform(-3, 3), rng.uniform(4.5, 6.5))
            for k in range(5)
        ]
        _dessiner_feuillage(painter, rng, touffes, "#5B8A3E")
        for xf, yf, r in touffes:
            for _ in range(2):
                _disque(
                    painter,
                    rng.choice(("#E0566B", "#F2A3AE")),
                    xf + rng.uniform(-r, r),
                    yf + rng.uniform(-r, r),
                    1.9,
                )

        painter.restore()


# 4 -- Halte sans bâtiment -----------------------------------------------------


class HalteCampagne:
    """Petite halte : un château d'eau pour la locomotive et un abri de bois."""

    LARGEUR_HALTE = 372.0

    def __init__(
        self,
        couleur_brique: QColor | str = "#B4623F",
        couleur_cuve: QColor | str = "#4B7068",
        couleur_bois: QColor | str = "#9A6B43",
        couleur_tuile: QColor | str = "#B65E3E",
    ):
        self.couleur_brique = QColor(couleur_brique)
        self.couleur_cuve = QColor(couleur_cuve)
        self.couleur_bois = QColor(couleur_bois)
        self.couleur_tuile = QColor(couleur_tuile)

    def _chateau_eau(self, painter: QPainter, x: float) -> None:
        """Cuve de tôle rivetée sur une tour de brique."""
        pierre = "#E9DCC2"

        _bloc(
            painter,
            x - 32,
            -160,
            x + 32,
            Y_PIED,
            _colonne(x - 32, x + 32, self.couleur_brique),
        )
        y, rang = Y_PIED - 5, 0
        while y > -158:
            _trait(
                painter, QColor(240, 220, 195, 70), 0.6, (x - 31.5, y), (x + 31.5, y)
            )
            for k in range(-3, 4):
                xj = x + k * 9 + (4.5 if rang % 2 else 0)
                if abs(xj - x) < 31:
                    _trait(
                        painter, QColor(240, 220, 195, 60), 0.6, (xj, y), (xj, y - 5)
                    )
            y, rang = y - 5, rang + 1
        for y in (Y_PIED - 9, -112):
            _bloc(
                painter,
                x - 34,
                y,
                x + 34,
                y + (9 if y > -100 else 4),
                _colonne(x - 34, x + 34, pierre),
                0.8,
            )

        # Porte et œil-de-bœuf
        _bloc(painter, x - 11, -101, x + 11, Y_PIED, pierre, 10)
        _bloc(painter, x - 8, -98, x + 8, Y_PIED, _pan(-98, Y_PIED, "#3F7266"), 7.5)
        _trait(painter, "#2B5148", 1.0, (x, -96), (x, Y_PIED - 1))
        _disque(painter, pierre, x, -130, 9)
        _disque(painter, "#4C6570", x, -130, 6)
        _trait(painter, pierre, 1.2, (x - 6, -130), (x + 6, -130))
        _trait(painter, pierre, 1.2, (x, -136), (x, -124))

        # Cuve, cerclages et rivets
        _polygone(
            painter,
            _colonne(x - 45, x + 45, _assombrir(self.couleur_cuve, 0.25)),
            (x - 30, -152),
            (x - 45, -166),
            (x + 45, -166),
            (x + 30, -152),
        )
        _bloc(
            painter,
            x - 46,
            -224,
            x + 46,
            -165,
            _colonne(x - 46, x + 46, self.couleur_cuve),
            1,
        )
        for y in (-222, -195, -168):
            _trait(
                painter,
                _assombrir(self.couleur_cuve, 0.38),
                2.2,
                (x - 46, y),
                (x + 46, y),
            )
            for k in range(-5, 6):
                xr = x + 45 * math.sin(k * math.pi / 11)
                _disque(painter, _eclaircir(self.couleur_cuve, 0.35), xr, y, 0.9)

        # Jauge, échelle et toit conique
        _bloc(painter, x + 17, -216, x + 22, -174, "#F3EEDF", 0.8)
        for k in range(7):
            _trait(
                painter,
                "#2A3033",
                0.8,
                (x + 17.5, -213 + k * 6),
                (x + 20, -213 + k * 6),
            )
        _bloc(painter, x + 15.5, -198, x + 23.5, -195.5, "#C8392F", 0.6)
        for xe in (x - 30, x - 21):
            _trait(painter, "#2F4640", 1.4, (xe, -222), (xe, -150))
        for k in range(11):
            _trait(
                painter,
                "#2F4640",
                1.0,
                (x - 30, -218 + k * 6.6),
                (x - 21, -218 + k * 6.6),
            )
        _polygone(
            painter,
            _horizontal(
                x - 51, x + 51, (0.0, "#66747D"), (0.35, "#8D9AA2"), (1.0, "#414D55")
            ),
            (x - 51, -223),
            (x, -254),
            (x + 51, -223),
        )
        _trait(painter, "#3A454C", 1.6, (x - 51, -223), (x + 51, -223))
        _trait(painter, "#A7B1B5", 1.8, (x, -254), (x, -264))
        _disque(painter, "#A7B1B5", x, -262, 2.4)

        # Bras qui remplit les locomotives
        _trait(
            painter,
            "#33413C",
            5.0,
            (x + 44, -176),
            (x + 82, -176),
            (x + 86, -170),
            (x + 86, -158),
        )
        _trait(painter, "#5F7F75", 1.4, (x + 45, -177.4), (x + 81, -177.4))
        _trait(painter, "#33413C", 1.2, (x + 46, -206), (x + 80, -178))
        _bloc(
            painter,
            x + 82.5,
            -160,
            x + 89.5,
            -140,
            _colonne(x + 82, x + 90, "#3B3530"),
            1.5,
        )

    def _abri(
        self, painter: QPainter, rng: random.Random, x1: float, x2: float
    ) -> None:
        """Abri de planches ouvert sur la voie, au toit de tuiles."""
        fonce = _assombrir(self.couleur_bois, 0.38)

        _bloc(
            painter,
            x1 + 6,
            -142,
            x2 - 6,
            Y_PIED,
            _vertical(
                -142,
                Y_PIED,
                (0.0, _assombrir(self.couleur_bois, 0.50)),
                (1.0, _assombrir(self.couleur_bois, 0.18)),
            ),
        )
        x = x1 + 6
        while x < x2 - 6:
            _trait(
                painter,
                _avec_alpha(_assombrir(self.couleur_bois, 0.62), 150),
                0.8,
                (x, -141),
                (x, Y_PIED),
            )
            x += 7

        # Affiche, horaires et banc
        _bloc(painter, x1 + 28, -118, x1 + 56, -82, "#F1E6CC", 0.8)
        _bloc(
            painter,
            x1 + 30,
            -116,
            x1 + 54,
            -98,
            _vertical(-116, -98, (0.0, "#8FC4DC"), (1.0, "#F2D58A")),
        )
        _polygone(
            painter,
            "#5B8A3E",
            (x1 + 30, -98),
            (x1 + 38, -108),
            (x1 + 45, -102),
            (x1 + 54, -107),
            (x1 + 54, -98),
        )
        for k in range(3):
            _trait(
                painter,
                "#8A5E3B",
                1.0,
                (x1 + 33, -94 + 4 * k),
                (x1 + 51 - 5 * k, -94 + 4 * k),
            )
        _bloc(painter, x2 - 60, -114, x2 - 34, -84, "#23406B", 0.8)
        for k in range(5):
            _trait(
                painter,
                "#DDE6EE",
                0.9,
                (x2 - 56, -109 + 5 * k),
                (x2 - 38, -109 + 5 * k),
            )
        for y in (-78, -70, -64):
            _bloc(
                painter,
                x1 + 24,
                y,
                x2 - 24,
                y + (4 if y > -65 else 5),
                _pan(y, y + 5, _eclaircir(self.couleur_bois, 0.12)),
                0.8,
            )
        for x in (x1 + 32, (x1 + x2) / 2, x2 - 32):
            _bloc(painter, x - 1.8, -60, x + 1.8, Y_PIED, fonce)

        # Poteaux à goussets
        for x in (x1 + 8, (x1 + x2) / 2, x2 - 8):
            _bloc(
                painter,
                x - 3.4,
                -146,
                x + 3.4,
                Y_PIED + 3,
                _horizontal(
                    x - 3.4,
                    x + 3.4,
                    (0.0, _eclaircir(self.couleur_bois, 0.18)),
                    (1.0, _assombrir(self.couleur_bois, 0.22)),
                ),
            )
            for cote in (-1, 1):
                if x1 + 8 <= x + cote * 14 <= x2 - 8:
                    _trait(
                        painter,
                        self.couleur_bois,
                        3.0,
                        (x, -128),
                        (x + cote * 14, -143),
                    )

        # Toit de tuiles
        y1, y2 = -178.0, -144.0
        toit = QPainterPath(QPointF(x1 - 10, y2))
        for px, py in ((x1 + 12, y1), (x2 - 12, y1), (x2 + 10, y2)):
            toit.lineTo(px, py)
        toit.closeSubpath()
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(
            _vertical(
                y1,
                y2,
                (0.0, _eclaircir(self.couleur_tuile, 0.18)),
                (1.0, _assombrir(self.couleur_tuile, 0.14)),
            )
        )
        painter.drawPath(toit)
        painter.save()
        painter.setClipPath(toit, Qt.ClipOperation.IntersectClip)
        for rang in range(6):
            y = y1 + (rang + 1) * (y2 - y1) / 6
            for i in range(int((x2 - x1 + 20) / 6) + 2):
                x = x1 - 10 + (i - (0.5 if rang % 2 else 0)) * 6
                ton = _melanger(
                    self.couleur_tuile,
                    rng.choice(("#E08A5C", "#8E4027")),
                    rng.uniform(0.0, 0.45),
                )
                _bloc(painter, x + 0.3, y - 6, x + 5.7, y, _avec_alpha(ton, 150), 1.6)
            _trait(painter, QColor(70, 28, 14, 90), 0.8, (x1 - 10, y), (x2 + 10, y))
        painter.restore()
        _trait(
            painter,
            _eclaircir(self.couleur_tuile, 0.14),
            3.4,
            (x1 + 12, y1),
            (x2 - 12, y1),
        )
        _bloc(
            painter,
            x1 - 10,
            y2 - 0.6,
            x2 + 10,
            y2 + 4,
            _pan(y2, y2 + 4, self.couleur_bois),
            0.6,
        )

    def peindre(self, painter: QPainter, x: float) -> None:
        """Dessine la halte, dont le bord gauche est en `x`."""
        rng = random.Random(47)
        painter.save()
        painter.translate(x, 0.0)

        _bloc(
            painter,
            0,
            Y_PIED - 2,
            self.LARGEUR_HALTE,
            Y_PIED + 7,
            _vertical(
                Y_PIED - 2,
                Y_PIED + 7,
                (0.0, QColor(30, 24, 16, 110)),
                (1.0, QColor(30, 24, 16, 0)),
            ),
        )
        self._abri(painter, rng, 162, 362)
        self._chateau_eau(painter, 58)

        painter.restore()


# 5 -- Panneau et barrière -----------------------------------------------------


class PanneauGare:
    """
    Panneau du nom de la gare, avec la plaque de progression.

    Les deux plaques partagent la même poutre, la même hauteur et le même
    encadrement. Elles dépassent au-dessus du train à quai.
    """

    Y_HAUT = -206.0
    Y_BAS = -148.0
    LARGEUR_MAX = 296.0

    def __init__(
        self,
        couleur_fond: QColor | str = "#FBF3DF",
        couleur_bord: QColor | str = "#23406B",
        couleur_texte: QColor | str = "#1E2F4A",
        couleur_bois: QColor | str = "#7A5638",
    ):
        self.couleur_fond = QColor(couleur_fond)
        self.couleur_bord = QColor(couleur_bord)
        self.couleur_texte = QColor(couleur_texte)
        self.couleur_bois = QColor(couleur_bois)

    def _plaque(
        self, painter: QPainter, rect: QRectF, lignes: list, police: QFont
    ) -> None:
        """Plaque émaillée à double filet, vissée aux quatre coins."""
        x1, y1, x2, y2 = rect.left(), rect.top(), rect.right(), rect.bottom()

        _bloc(painter, x1 + 1.5, y1 + 2, x2 + 2.5, y2 + 3, QColor(20, 18, 14, 60), 5)
        _bloc(painter, x1, y1, x2, y2, self.couleur_bord, 5)
        _bloc(
            painter, x1 + 3, y1 + 3, x2 - 3, y2 - 3, _pan(y1, y2, self.couleur_fond), 3
        )
        painter.setPen(QPen(self.couleur_bord, 0.9))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRoundedRect(rect.adjusted(5.4, 5.4, -5.4, -5.4), 2, 2)
        for x in (x1 + 8.5, x2 - 8.5):
            for y in (y1 + 8.5, y2 - 8.5):
                _disque(painter, "#A08A5C", x, y, 1.1)
        _ecrire(painter, rect, lignes, police, self.couleur_texte)

    def peindre(
        self, painter: QPainter, centre: float, nom: str, progression: str | None
    ) -> None:
        """Dessine l'ensemble, centré sur l'abscisse `centre`."""
        haut, bas = self.Y_HAUT, self.Y_BAS
        lignes, police, occupee = _ajuster_texte(
            nom, "Segoe UI", self.LARGEUR_MAX - 34, 44, 31
        )
        large = max(168.0, occupee + 38)
        cote = 72.0 if progression else 0.0
        ecart = 9.0 if progression else 0.0
        x1 = centre - (large + ecart + cote) / 2
        x2 = x1 + large + ecart + cote

        # Portique de bois
        bois = self.couleur_bois
        for x in (x1 + 24, x2 - 24):
            _disque(painter, QColor(20, 18, 14, 60), x + 3, Y_NEZ - 9, 10, 2)
            _bloc(
                painter,
                x - 4,
                haut - 7,
                x + 4,
                Y_NEZ - 9,
                _colonne(x - 4, x + 4, bois),
                1,
            )
            _bloc(
                painter,
                x - 6,
                Y_NEZ - 20,
                x + 6,
                Y_NEZ - 8,
                _colonne(x - 6, x + 6, "#9A948A"),
                1,
            )
            for sens in (-1, 1):
                _trait(
                    painter,
                    _assombrir(bois, 0.12),
                    2.6,
                    (x, bas + 24),
                    (x + sens * 14, bas + 5),
                )
        _bloc(
            painter,
            x1 - 4,
            haut - 9,
            x2 + 4,
            haut - 4,
            _pan(haut - 9, haut - 4, bois),
            1,
        )
        _bloc(
            painter, x1 + 4, bas + 2, x2 - 4, bas + 6, _pan(bas + 2, bas + 6, bois), 1
        )

        self._plaque(painter, QRectF(x1, haut, large, bas - haut), lignes, police)
        if progression:
            lignes, police, _ = _ajuster_texte(
                progression, "Segoe UI", cote - 20, 44, 27
            )
            self._plaque(
                painter, QRectF(x2 - cote, haut, cote, bas - haut), lignes, police
            )


class BarriereGare:
    """
    Barrière de sortie, à bras équilibré par un contrepoids.

    Fermée, elle tient juste devant la locomotive arrêtée. `ouverture` va de 0
    (bras horizontal) à 1 (bras relevé).
    """

    X_PIVOT = 962.0
    Y_PIVOT = -33.0
    LONGUEUR = 101.0
    ANGLE_OUVERTE = 80.0

    def __init__(
        self,
        couleur_claire: QColor | str = "#FBF6EA",
        couleur_rouge: QColor | str = "#C8392F",
        couleur_socle: QColor | str = "#3F4A4E",
    ):
        self.couleur_claire = QColor(couleur_claire)
        self.couleur_rouge = QColor(couleur_rouge)
        self.couleur_socle = QColor(couleur_socle)

    def peindre(self, painter: QPainter, ouverture: float = 0.0) -> None:
        """Dessine le socle puis le bras, devant la voie."""
        x, y = self.X_PIVOT, self.Y_PIVOT

        # Dalle, fût et capot
        _disque(painter, QColor(20, 18, 14, 80), x + 4, 21, 23, 3.6)
        _bloc(painter, x - 14, 12, x + 14, 21, _pan(12, 21, "#B9B2A4"), 1.5)
        _bloc(
            painter,
            x - 7,
            y - 4,
            x + 7,
            13,
            _colonne(x - 7, x + 7, self.couleur_socle),
            1.5,
        )
        for k in range(3):
            _bloc(
                painter,
                x - 7,
                -20 + k * 11,
                x + 7,
                -15 + k * 11,
                _colonne(x - 7, x + 7, self.couleur_claire),
            )

        painter.save()
        painter.translate(x, y)
        painter.rotate(self.ANGLE_OUVERTE * max(0.0, min(1.0, ouverture)))

        # Contrepoids, puis bras effilé à bandes
        _bloc(painter, 4, -2.4, 24, 2.4, self.couleur_socle, 1)
        _bloc(painter, 15, -8, 28, 8, _pan(-8, 8, self.couleur_socle), 2)
        n = 7
        for i in range(n):
            t1, t2 = i / n, (i + 1) / n
            x1, x2 = -self.LONGUEUR * t1, -self.LONGUEUR * t2
            e1, e2 = 4.6 - 1.8 * t1, 4.6 - 1.8 * t2
            couleur = self.couleur_rouge if i % 2 else self.couleur_claire
            _polygone(
                painter,
                _pan(-4.6, 4.6, couleur),
                (x1, -e1),
                (x2 - 0.2, -e2),
                (x2 - 0.2, e2),
                (x1, e1),
            )

        # Lanterne rouge au milieu du bras
        _bloc(painter, -56, 3, -48, 12, "#2A3033", 1.2)
        _disque(painter, "#F0503C", -52, 7.5, 2.8)
        painter.restore()

        _disque(painter, _eclaircir(self.couleur_socle, 0.25), x, y, 5.4)
        _disque(painter, "#D9DEE0", x, y, 2.0)


# 6 -- Classe principale de gare -----------------------------------------------


class GareCampagne:
    """
    Petite gare de campagne destinée à l'animation du train.

    Contrairement aux grandes gares :
        - elle ne masque pas le paysage ;
        - elle ne provoque pas de changement de décor ;
        - elle comporte un bâtiment, ou une simple halte avec château d'eau ;
        - elle dispose d'une barrière de sortie.

    La gare est dessinée en deux couches :
        - `peindre_arriere` avant les rails et le train ;
        - `peindre_avant` après le train.
    """

    masque_paysage = False
    masque_rails = False

    def __init__(
        self,
        avec_maison: bool = True,
        maison_a_gauche: bool = True,
        couleur_quai: QColor | str = "#D0C4AA",
        couleur_bord_quai: QColor | str = "#EFE6D2",
        couleur_pierre: QColor | str = "#A39A8B",
        lampadaire_allume: bool = False,
    ):
        self.avec_maison = avec_maison
        self.maison_a_gauche = maison_a_gauche
        self.lampadaire_allume = lampadaire_allume

        self.couleur_quai = QColor(couleur_quai)
        self.couleur_bord_quai = QColor(couleur_bord_quai)
        self.couleur_pierre = QColor(couleur_pierre)

        self.panneau = PanneauGare()
        self.maison = MaisonGare()
        self.halte = HalteCampagne()
        self.barriere = BarriereGare()

    def largeur_recommandee(self, hauteur_scene: float) -> float:
        """Largeur idéale : la gare s'étend autant que la scène le permet."""
        return hauteur_scene * 3.4

    # --------------------------------------------------------------------------
    # Dessin arrière
    # --------------------------------------------------------------------------

    def _dessiner_quai(self, painter: QPainter, rng: random.Random) -> None:
        """Quai de gravier bordé de pierre, dont les bouts rejoignent le sol."""
        x1, x2, pente = 4.0, LARGEUR - 4.0, 36.0

        # Dessus, du fond du quai jusqu'au bord
        _polygone(
            painter,
            _vertical(
                Y_PIED,
                Y_NEZ,
                (0.0, _assombrir(self.couleur_quai, 0.10)),
                (1.0, _eclaircir(self.couleur_quai, 0.10)),
            ),
            (x1, Y_PIED + 22),
            (x1 + pente, Y_PIED),
            (x2 - pente, Y_PIED),
            (x2, Y_PIED + 22),
            (x2, -8),
            (x2 - pente, Y_NEZ),
            (x1 + pente, Y_NEZ),
            (x1, -8),
        )
        graviers = (
            _avec_alpha(_assombrir(self.couleur_quai, 0.24), 150),
            _avec_alpha(_eclaircir(self.couleur_quai, 0.45), 150),
        )
        for _ in range(520):
            x, y = rng.uniform(x1 + pente, x2 - pente), rng.uniform(
                Y_PIED + 1, Y_NEZ - 4
            )
            _disque(painter, rng.choice(graviers), x, y, 1.1, 0.6)

        # Parement de moellons
        _polygone(
            painter,
            _pan(Y_NEZ, 2, self.couleur_pierre),
            (x1, -8),
            (x1 + pente, Y_NEZ),
            (x2 - pente, Y_NEZ),
            (x2, -8),
            (x2, 3),
            (x1, 3),
        )
        for rang, y in enumerate((-26.0, -17.0)):
            x = x1 + pente - (8 if rang else 0)
            while x < x2 - pente:
                large = rng.uniform(13, 25)
                ton = _melanger(
                    self.couleur_pierre,
                    rng.choice(("#D8CDB8", "#7C7468")),
                    rng.uniform(0.05, 0.45),
                )
                _bloc(
                    painter,
                    x + 0.6,
                    y,
                    min(x + large, x2 - pente) - 0.6,
                    y + 8.2,
                    ton,
                    1.6,
                )
                x += large

        # Nez de quai
        for debut, fin in (
            ((x1, -8), (x1 + pente, Y_NEZ)),
            ((x2 - pente, Y_NEZ), (x2, -8)),
        ):
            _trait(painter, self.couleur_bord_quai, 4.0, debut, fin)
        _bloc(
            painter,
            x1 + pente,
            Y_NEZ - 3,
            x2 - pente,
            Y_NEZ + 2.4,
            _pan(Y_NEZ - 3, Y_NEZ + 3, self.couleur_bord_quai),
            0.6,
        )
        x = x1 + pente + 34
        while x < x2 - pente:
            _trait(
                painter,
                _assombrir(self.couleur_bord_quai, 0.25),
                0.8,
                (x, Y_NEZ - 2.6),
                (x, Y_NEZ + 2),
            )
            x += 34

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

        rng = random.Random(12)
        _ouvrir_repere(painter, rect, y_rail)

        # Le panneau occupe l'autre moitié du quai.
        batiment = self.maison if self.avec_maison else self.halte
        x_batiment = 84.0 if self.maison_a_gauche else 500.0

        # Buissons et herbes, entre le paysage et la gare
        for debut in (x_batiment - 26, x_batiment + 366):
            touffes = [
                (
                    debut + rng.uniform(0, 34),
                    Y_PIED - rng.uniform(4, 26),
                    rng.uniform(10, 16),
                )
                for _ in range(6)
            ]
            _dessiner_feuillage(painter, rng, touffes, "#6E9A47")
        _dessiner_herbes(painter, rng, 34, LARGEUR - 34, Y_PIED + 1, 9)

        self._dessiner_quai(painter, rng)
        batiment.peindre(painter, x_batiment)

        _dessiner_lampadaire(painter, 58, self.lampadaire_allume)
        _dessiner_lampadaire(painter, 922, self.lampadaire_allume)
        _dessiner_chariot(painter, 72 if self.maison_a_gauche else 52)
        _dessiner_chef_de_gare(painter, 886)

        # Herbes au pied des deux pentes
        for x1, x2, y1, y2 in ((0, 38, -4, -24), (LARGEUR - 38, LARGEUR, -24, -4)):
            for k in range(4):
                a, b = x1 + (x2 - x1) * k / 4, x1 + (x2 - x1) * (k + 1) / 4
                _dessiner_herbes(
                    painter, rng, a, b, y1 + (y2 - y1) * (k + 0.5) / 4 + 6, 11
                )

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
        """Dessine le nom de la gare et la progression."""
        if rect.width() <= 0 or rect.height() <= 0:
            return

        progression = f"{i}/{n}" if i is not None and n is not None else None

        _ouvrir_repere(painter, rect, y_rail)
        x_panneau = 658.0 if self.maison_a_gauche else 298.0
        self.panneau.peindre(painter, x_panneau, nom_pays, progression)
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

    def peindre_avant(
        self,
        painter: QPainter,
        rect: QRectF,
        y_rail: float | None = None,
        ouverture_barriere: float = 0.0,
        **kwargs,
    ) -> None:
        """Dessine la barrière devant le train."""
        if rect.width() <= 0 or rect.height() <= 0:
            return

        _ouvrir_repere(painter, rect, y_rail)
        self.barriere.peindre(painter, ouverture_barriere)
        painter.restore()

    # --------------------------------------------------------------------------
    # Dessin complet
    # --------------------------------------------------------------------------

    def peindre(
        self,
        painter: QPainter,
        rect: QRectF,
        nom_pays: str,
        i: int,
        n: int,
        y_rail: float | None = None,
        **kwargs,
    ) -> None:
        """
        Dessine la gare entièrement.

        Cette méthode est pratique pour tester la gare seule. Dans la scène
        finale, préférer `peindre_arriere` puis `peindre_avant`.
        """
        self.peindre_arriere(
            painter=painter, rect=rect, nom_pays=nom_pays, i=i, n=n, y_rail=y_rail
        )

        self.peindre_avant(painter=painter, rect=rect, y_rail=y_rail, **kwargs)
