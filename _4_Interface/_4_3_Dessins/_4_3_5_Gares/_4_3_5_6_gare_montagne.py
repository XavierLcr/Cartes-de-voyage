################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_5_Gares                                       #
# 4.3.5.6 – Classe de création d'une petite gare de montagne                   #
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


# 2 -- Neige et végétation -----------------------------------------------------


def _dessiner_neige(
    painter: QPainter,
    rng: random.Random,
    x1: float,
    x2: float,
    y: float,
    epaisseur: float,
) -> None:
    """Dépose une couche de neige bombée sur une arête horizontale."""
    n = max(2, round((x2 - x1) / (epaisseur * 2.2)))
    pas = (x2 - x1) / n

    contour = QPainterPath(QPointF(x1, y))
    contour.quadTo(x1 - epaisseur * 0.2, y - epaisseur, x1 + pas * 0.4, y - epaisseur)
    for i in range(1, n):
        x = x1 + i * pas
        haut = y - epaisseur * rng.uniform(0.85, 1.15)
        contour.quadTo(x - pas * 0.3, haut - epaisseur * 0.15, x, haut)
    contour.quadTo(x2 + epaisseur * 0.2, y - epaisseur, x2, y)
    for i in range(n):
        x = x2 - i * pas
        creux = epaisseur * rng.uniform(0.15, 0.55)
        contour.quadTo(x - pas / 2, y + creux, x - pas, y)

    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(
        _vertical(
            y - epaisseur, y + epaisseur * 0.5, (0.0, "#FFFFFF"), (1.0, "#CFDDEE")
        )
    )
    painter.drawPath(contour)


def _dessiner_glacons(
    painter: QPainter, rng: random.Random, x1: float, x2: float, y: float, taille: float
) -> None:
    """Suspend une rangée de glaçons sous un bord de toit."""
    x = x1
    while x < x2:
        longueur = taille * rng.uniform(0.35, 1.0)
        _polygone(
            painter,
            _vertical(
                y, y + longueur, (0.0, "#F4FAFF"), (1.0, QColor(176, 208, 232, 170))
            ),
            (x - 1.4, y),
            (x + 1.4, y),
            (x, y + longueur),
        )
        x += rng.uniform(3.5, 8.0)


def _dessiner_sapin(
    painter: QPainter,
    rng: random.Random,
    x: float,
    y: float,
    taille: float,
    neige: bool,
) -> None:
    """Sapin à étages retombants, enneigé ou non."""
    vert = _melanger("#2F6152", "#3F7A5A", rng.random())
    demi = taille * 0.29

    _disque(
        painter, QColor(40, 60, 90, 55), x + demi * 0.2, y, demi * 0.95, taille * 0.025
    )
    tronc = taille * 0.028
    _bloc(painter, x - tronc, y - taille * 0.14, x + tronc, y, "#5A3F2C")

    etages = 7
    for i in range(etages):
        t = i / etages
        large = demi * (1 - t) ** 0.85
        bas = y - taille * (0.09 + 0.80 * t)
        haut = bas - taille * (0.25 - 0.06 * t)

        # Bord inférieur dentelé
        n = 8
        dents = []
        for k in range(n + 1):
            u = 2 * k / n - 1
            creux = taille * (0.022 if k % 2 else 0.0)
            dents.append((x + u * large, bas - creux + taille * 0.030 * (1 - u * u)))
        teinte = _melanger(vert, "#1E3F38", 0.45 * (1 - t))
        _polygone(
            painter,
            _horizontal(
                x - large,
                x + large,
                (0.0, _eclaircir(teinte, 0.12)),
                (1.0, _assombrir(teinte, 0.25)),
            ),
            (x, haut),
            *reversed(dents),
        )
        if neige:
            _polygone(
                painter,
                _horizontal(
                    x - large, x + large * 0.6, (0.0, "#FFFFFF"), (1.0, "#D5E2F0")
                ),
                (x, haut),
                (x + large * 0.42, bas - taille * 0.052),
                (x + large * 0.22, bas - taille * 0.036),
                (x + large * 0.02, bas - taille * 0.066),
                (x - large * 0.28, bas - taille * 0.022),
                (x - large * 0.52, bas - taille * 0.044),
                (x - large * 0.94, bas - taille * 0.004),
            )


# 3 -- Chalet ------------------------------------------------------------------


class ChaletGare:
    """
    Chalet ferroviaire : rez-de-chaussée de pierre, étage de bois à balcon,
    grand toit à pignon et auvent d'attente.

    Il occupe `LARGEUR_CHALET` unités vers la droite et repose sur `Y_PIED`.
    """

    LARGEUR_CHALET = 378.0

    # Murs, pignon et débord du toit
    GAUCHE = 40.0
    DROITE = 270.0
    CENTRE = 155.0
    Y_ETAGE = -118.0
    Y_FAITE = -284.0
    Y_EGOUT = -174.0
    DEBORD = 158.0

    def __init__(
        self,
        couleur_bois: QColor | str = "#A8713F",
        couleur_bois_fonce: QColor | str = "#6A4529",
        couleur_pierre: QColor | str = "#A39A90",
        couleur_toit: QColor | str = "#5B4A40",
        couleur_vitre: QColor | str = "#B8D6E2",
        couleur_accent: QColor | str = "#B8402F",
        lampes_allumees: bool = True,
        avec_neige: bool = False,
    ):
        self.couleur_bois = QColor(couleur_bois)
        self.couleur_bois_fonce = QColor(couleur_bois_fonce)
        self.couleur_pierre = QColor(couleur_pierre)
        self.couleur_toit = QColor(couleur_toit)
        self.couleur_vitre = QColor(couleur_vitre)
        self.couleur_accent = QColor(couleur_accent)
        self.lampes_allumees = lampes_allumees
        self.avec_neige = avec_neige

    # --------------------------------------------------------------------------
    # Murs
    # --------------------------------------------------------------------------

    def _mur_pierre(self, painter: QPainter, rng: random.Random) -> None:
        """Rez-de-chaussée en pierres irrégulières, liées au mortier."""
        x1, x2, y1 = self.GAUCHE, self.DROITE, self.Y_ETAGE
        _bloc(
            painter,
            x1,
            y1,
            x2,
            Y_PIED,
            _pan(y1, Y_PIED, _eclaircir(self.couleur_pierre, 0.28)),
        )

        y = y1 + 1
        while y < Y_PIED - 1:
            haut = min(rng.uniform(8.5, 11.5), Y_PIED - 1 - y)
            x = x1 + 1
            while x < x2 - 1:
                large = min(rng.uniform(11, 23), x2 - 1 - x)
                ton = _melanger(
                    self.couleur_pierre,
                    rng.choice(("#C9BCA9", "#6E6862", "#8C7F74")),
                    rng.uniform(0.1, 0.6),
                )
                _bloc(
                    painter,
                    x + 0.5,
                    y + 0.5,
                    x + large - 0.5,
                    y + haut - 0.5,
                    _pan(y, y + haut, ton),
                    2.6,
                )
                x += large
            y += haut

    def _mur_bois(self, painter: QPainter) -> None:
        """Étage et pignon en madriers, sous l'ombre du toit."""
        x1, x2, c = self.GAUCHE, self.DROITE, self.CENTRE

        # Le mur suit exactement la pente du toit.
        pente = (self.Y_EGOUT - self.Y_FAITE) / self.DEBORD
        y_angle = self.Y_FAITE + 6 + pente * (c - x1)

        pignon = QPainterPath(QPointF(x1, self.Y_ETAGE))
        for x, y in (
            (x1, y_angle),
            (c, self.Y_FAITE + 6),
            (x2, y_angle),
            (x2, self.Y_ETAGE),
        ):
            pignon.lineTo(x, y)
        pignon.closeSubpath()

        painter.save()
        painter.setClipPath(pignon, Qt.ClipOperation.IntersectClip)
        y = self.Y_ETAGE
        while y > self.Y_FAITE:
            _bloc(
                painter,
                x1,
                y - 8,
                x2,
                y,
                _vertical(
                    y - 8,
                    y,
                    (0.0, _eclaircir(self.couleur_bois, 0.16)),
                    (0.6, self.couleur_bois),
                    (1.0, _assombrir(self.couleur_bois, 0.38)),
                ),
            )
            y -= 8

        # Ombre portée par le débord du toit
        for largeur, alpha in ((34, 34), (22, 42), (11, 52)):
            painter.setPen(QPen(QColor(38, 20, 8, alpha), largeur * 2))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawPolyline(
                QPolygonF(
                    [
                        QPointF(x1 - 20, y_angle + 20 * pente),
                        QPointF(c, self.Y_FAITE),
                        QPointF(x2 + 20, y_angle + 20 * pente),
                    ]
                )
            )
        painter.restore()

        # Abouts des madriers croisés aux angles
        y = self.Y_ETAGE
        while y > y_angle + 10:
            for debut in (x1 - 5, x2 - 3):
                _bloc(
                    painter,
                    debut,
                    y - 7.4,
                    debut + 8,
                    y - 0.6,
                    _pan(y - 8, y, _melanger(self.couleur_bois, "#E0B27C", 0.35)),
                    2.2,
                )
            y -= 16

    # --------------------------------------------------------------------------
    # Ouvertures
    # --------------------------------------------------------------------------

    def _vitrage(self, y1: float, y2: float) -> QBrush:
        """Lumière chaude de l'intérieur, ou reflet du ciel."""
        if self.lampes_allumees:
            return _vertical(
                y1, y2, (0.0, "#FFF0BE"), (0.6, "#FFD07A"), (1.0, "#EFA24C")
            )
        return _vertical(
            y1,
            y2,
            (0.0, _eclaircir(self.couleur_vitre, 0.3)),
            (1.0, _assombrir(self.couleur_vitre, 0.4)),
        )

    def _fenetre(
        self,
        painter: QPainter,
        rng: random.Random,
        x: float,
        demi: float,
        y1: float,
        y2: float,
    ) -> None:
        """Fenêtre à petits bois, volets rouges percés d'un cœur."""
        fonce = self.couleur_bois_fonce

        for cote in (-1, 1):
            v1, v2 = sorted((x + cote * (demi + 3), x + cote * (demi + 17)))
            _bloc(painter, v1 + 1, y1 + 1, v2 + 1.4, y2 + 1.4, QColor(30, 16, 8, 80))
            _bloc(painter, v1, y1, v2, y2, _pan(y1, y2, self.couleur_accent), 0.8)
            for y in (y1 + 5, y2 - 6):
                _trait(
                    painter,
                    _assombrir(self.couleur_accent, 0.32),
                    1.6,
                    (v1 + 1.5, y),
                    (v2 - 1.5, y),
                )
            xc, yc = (v1 + v2) / 2, (y1 + y2) / 2 - 1
            coeur = QPainterPath(QPointF(xc, yc + 4))
            coeur.cubicTo(
                QPointF(xc - 6, yc - 1),
                QPointF(xc - 2.6, yc - 5),
                QPointF(xc, yc - 1.6),
            )
            coeur.cubicTo(
                QPointF(xc + 2.6, yc - 5), QPointF(xc + 6, yc - 1), QPointF(xc, yc + 4)
            )
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor("#FBEFD8"))
            painter.drawPath(coeur)

        if self.lampes_allumees:
            _halo(painter, "#FFCF80", x, (y1 + y2) / 2, demi * 2.6, 90)
        _bloc(
            painter, x - demi - 3, y1 - 3, x + demi + 3, y2 + 3, _pan(y1, y2, fonce), 1
        )
        _bloc(painter, x - demi, y1, x + demi, y2, self._vitrage(y1, y2))

        # Rideaux à carreaux et petits bois
        for cote in (-1, 1):
            _polygone(
                painter,
                QColor(255, 255, 255, 150),
                (x + cote * demi, y1),
                (x + cote * 1.5, y1),
                (x + cote * demi * 0.62, y1 + (y2 - y1) * 0.5),
                (x + cote * demi, y1 + (y2 - y1) * 0.62),
            )
        _trait(painter, fonce, 1.8, (x, y1), (x, y2))
        _trait(
            painter,
            fonce,
            1.4,
            (x - demi, y1 + (y2 - y1) * 0.45),
            (x + demi, y1 + (y2 - y1) * 0.45),
        )
        _bloc(
            painter,
            x - demi - 5,
            y2 + 2,
            x + demi + 5,
            y2 + 5.5,
            _pan(y2 + 2, y2 + 6, self.couleur_bois),
        )
        if self.avec_neige:
            _dessiner_neige(painter, rng, x - demi - 5, x + demi + 5, y2 + 2.4, 3.4)

    def _porte(self, painter: QPainter, x: float, demi: float, y1: float) -> None:
        """Porte cintrée à deux vantaux, avec sa couronne de sapin."""
        arc = QPainterPath(QPointF(x - demi - 5, Y_PIED))
        arc.lineTo(x - demi - 5, y1 + 8)
        arc.quadTo(x, y1 - 14, x + demi + 5, y1 + 8)
        arc.lineTo(x + demi + 5, Y_PIED)
        arc.closeSubpath()
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(_eclaircir(self.couleur_pierre, 0.34))
        painter.drawPath(arc)

        baie = QPainterPath(QPointF(x - demi, Y_PIED))
        baie.lineTo(x - demi, y1 + 10)
        baie.quadTo(x, y1 - 7, x + demi, y1 + 10)
        baie.lineTo(x + demi, Y_PIED)
        baie.closeSubpath()
        painter.setBrush(_pan(y1, Y_PIED, self.couleur_bois_fonce))
        painter.drawPath(baie)

        for cote in (-1, 1):
            a, b = sorted((x + cote * 2, x + cote * (demi - 3)))
            _bloc(painter, a, y1 + 11, b, y1 + 30, self._vitrage(y1 + 10, y1 + 30), 1)
            _bloc(
                painter,
                a,
                y1 + 34,
                b,
                Y_PIED - 4,
                _assombrir(self.couleur_bois_fonce, 0.25),
                1,
            )
            _trait(
                painter,
                self.couleur_bois_fonce,
                1.2,
                ((a + b) / 2, y1 + 11),
                ((a + b) / 2, y1 + 30),
            )
        _trait(
            painter,
            _assombrir(self.couleur_bois_fonce, 0.5),
            1.2,
            (x, y1 + 2),
            (x, Y_PIED),
        )
        _disque(painter, "#E3BE5C", x + 3.2, Y_PIED - 24, 1.4)

        for k in range(16):
            a = k * math.pi / 8
            _disque(
                painter,
                "#3F7A4C" if k % 2 else "#2F6140",
                x + 8 * math.cos(a),
                y1 + 22 + 8 * math.sin(a),
                2.9,
            )
        for k in range(5):
            a = k * 2 * math.pi / 5 + 0.4
            _disque(
                painter, "#D8432F", x + 8 * math.cos(a), y1 + 22 + 8 * math.sin(a), 1.3
            )
        _polygone(
            painter,
            "#D8432F",
            (x, y1 + 30),
            (x - 6, y1 + 27),
            (x - 5, y1 + 34),
            (x, y1 + 30),
            (x + 5, y1 + 34),
            (x + 6, y1 + 27),
        )

    # --------------------------------------------------------------------------
    # Balcon, toit et auvent
    # --------------------------------------------------------------------------

    def _balcon(self, painter: QPainter, rng: random.Random) -> None:
        """Balcon de planches découpées, sur toute la façade."""
        x1, x2 = self.GAUCHE - 14, self.DROITE + 14
        y1, y2 = -141.0, -116.0
        fonce = self.couleur_bois_fonce

        _bloc(painter, x1 + 6, y2 + 5, x2 - 6, y2 + 13, QColor(20, 12, 6, 70))
        for x in (
            x1 + 16,
            x1 + 72,
            (x1 + x2) / 2 - 38,
            (x1 + x2) / 2 + 38,
            x2 - 72,
            x2 - 16,
        ):
            _polygone(
                painter,
                _assombrir(fonce, 0.12),
                (x - 3, y2 + 4),
                (x + 3, y2 + 4),
                (x + 3, y2 + 11),
                (x - 3, y2 + 19),
            )

        pas = (x2 - x1) / 34
        for i in range(34):
            x = x1 + (i + 0.5) * pas
            _bloc(
                painter,
                x - pas * 0.42,
                y1 + 2,
                x + pas * 0.42,
                y2,
                _pan(y1, y2, _melanger(self.couleur_bois, "#E0B27C", 0.22)),
                0.8,
            )
            _disque(
                painter, _assombrir(fonce, 0.25), x + pas / 2, (y1 + y2) / 2, 1.5, 2.8
            )
        _bloc(painter, x1 - 2, y1 - 1, x2 + 2, y1 + 3.6, _pan(y1 - 1, y1 + 4, fonce), 1)
        _bloc(painter, x1 - 3, y2 - 1, x2 + 3, y2 + 5, _pan(y2 - 1, y2 + 5, fonce), 1)

        if self.avec_neige:
            _dessiner_neige(painter, rng, x1 - 2, x2 + 2, y1, 5.0)
        else:
            for _ in range(130):
                x = rng.uniform(x1 + 4, x2 - 4)
                _disque(
                    painter,
                    rng.choice(("#4E7F3A", "#4E7F3A", "#D8432F", "#F08C7E")),
                    x,
                    y1 - rng.uniform(-2, 5),
                    rng.uniform(1.4, 2.4),
                )

    def _toit(self, painter: QPainter, rng: random.Random) -> None:
        """Grand toit à deux pans vu de face, chargé de neige."""
        c, demi = self.CENTRE, self.DEBORD
        haut, bas = self.Y_FAITE, self.Y_EGOUT
        epais = 9.0

        # Pannes qui dépassent sous le débord
        for t in (0.34, 0.68):
            for cote in (-1, 1):
                x, y = c + cote * demi * t, haut + (bas - haut) * t + epais
                _bloc(
                    painter,
                    x - 4,
                    y - 1,
                    x + 4,
                    y + 7,
                    _pan(y, y + 7, self.couleur_bois_fonce),
                    1,
                )

        # Planches de rive
        rive = (
            (c - demi, bas),
            (c, haut),
            (c + demi, bas),
            (c + demi, bas + epais + 1),
            (c, haut + epais + 3),
            (c - demi, bas + epais + 1),
        )
        _polygone(
            painter,
            _pan(
                haut, bas + epais, _melanger(self.couleur_toit, self.couleur_bois, 0.35)
            ),
            *rive,
        )
        _trait(
            painter,
            _assombrir(self.couleur_toit, 0.35),
            1.2,
            (c - demi, bas + epais + 1),
            (c, haut + epais + 3),
            (c + demi, bas + epais + 1),
        )
        _trait(
            painter,
            _melanger(self.couleur_bois, "#F0CE9C", 0.4),
            1.0,
            (c - demi + 3, bas + 4.5),
            (c, haut + 6),
            (c + demi - 3, bas + 4.5),
        )

        if not self.avec_neige:
            _trait(
                painter,
                _eclaircir(self.couleur_toit, 0.2),
                3.4,
                (c - demi, bas),
                (c, haut),
                (c + demi, bas),
            )
            return

        # Épaisse couche de neige, arrondie aux égouts et au faîte
        neige = QPainterPath(QPointF(c - demi - 3, bas + 3))
        neige.cubicTo(
            QPointF(c - demi - 9, bas - 4),
            QPointF(c - demi - 4, bas - 13),
            QPointF(c - demi + 8, bas - 18),
        )
        for t in (0.25, 0.5, 0.75):
            x, y = c - demi * (1 - t), bas + (haut - bas) * t
            neige.lineTo(x, y - 12 + rng.uniform(-1.6, 1.6))
        neige.quadTo(c, haut - 19, c + demi * 0.25, bas + (haut - bas) * 0.75 - 12)
        for t in (0.5, 0.75):
            x, y = c + demi * t, haut + (bas - haut) * t
            neige.lineTo(x, y - 12 + rng.uniform(-1.6, 1.6))
        neige.lineTo(c + demi - 8, bas - 18)
        neige.cubicTo(
            QPointF(c + demi + 4, bas - 13),
            QPointF(c + demi + 9, bas - 4),
            QPointF(c + demi + 3, bas + 3),
        )
        for t in (0.85, 0.7, 0.55, 0.4, 0.2):
            x, y = c + demi * t, haut + (bas - haut) * t
            neige.quadTo(
                x + demi * 0.08, y + demi * 0.08 * 0.7 + rng.uniform(1, 4), x, y + 0.6
            )
        neige.lineTo(c, haut + 2)
        for t in (0.2, 0.4, 0.55, 0.7, 0.85, 1.0):
            x, y = c - demi * t, haut + (bas - haut) * t
            neige.quadTo(
                x + demi * 0.08, y - demi * 0.08 * 0.7 + rng.uniform(1, 4), x, y + 0.6
            )
        neige.closeSubpath()
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(
            _horizontal(
                c - demi,
                c + demi,
                (0.0, "#FFFFFF"),
                (0.5, "#F6FAFE"),
                (0.52, "#E2ECF7"),
                (1.0, "#C9D9EC"),
            )
        )
        painter.drawPath(neige)

        for cote in (-1, 1):
            a, b = sorted((c + cote * demi, c + cote * (demi - 26)))
            _dessiner_glacons(painter, rng, a + 2, b - 2, bas + 3, 13)

    def _cheminee(self, painter: QPainter, rng: random.Random, x: float) -> None:
        """Souche de pierre, coiffée d'une dalle."""
        y1, y2 = -296.0, -224.0
        _bloc(
            painter,
            x - 12,
            y1,
            x + 12,
            y2,
            _colonne(x - 12, x + 12, self.couleur_pierre),
            1,
        )
        y = y1 + 3
        while y < y2:
            for dx in (-8, 0, 8):
                ton = _melanger(
                    self.couleur_pierre,
                    rng.choice(("#D0C4B4", "#655F5A")),
                    rng.uniform(0.1, 0.5),
                )
                _bloc(
                    painter,
                    x + dx - 3.7,
                    y,
                    x + dx + 3.7,
                    y + 6,
                    _avec_alpha(ton, 190),
                    1.6,
                )
            y += 7
        _bloc(
            painter,
            x - 15,
            y1 - 3,
            x + 15,
            y1 + 2,
            _pan(y1 - 3, y1 + 2, _assombrir(self.couleur_pierre, 0.15)),
            1,
        )
        if self.avec_neige:
            _dessiner_neige(painter, rng, x - 15, x + 15, y1 - 2.6, 6.5)

    def _auvent(self, painter: QPainter, rng: random.Random) -> None:
        """Auvent d'attente contre le chalet : banc, bûches et horaires."""
        x1, x2 = self.DROITE, self.LARGEUR_CHALET - 12
        fonce = self.couleur_bois_fonce

        # Fond de planches dans l'ombre
        _bloc(
            painter,
            x1,
            -150,
            x2,
            Y_PIED,
            _vertical(
                -150,
                Y_PIED,
                (0.0, _assombrir(self.couleur_bois, 0.55)),
                (1.0, _assombrir(self.couleur_bois, 0.22)),
            ),
        )
        x = x1 + 7
        while x < x2:
            _trait(painter, QColor(30, 16, 8, 110), 0.9, (x, -146), (x, Y_PIED))
            x += 8

        # Bûches empilées
        for rang in range(6):
            for k in range(6 - rang % 2):
                xb = x2 - 50 + k * 8 + (4 if rang % 2 else 0)
                yb = Y_PIED - 4.4 - rang * 7.2
                _disque(painter, fonce, xb, yb, 4.2)
                _disque(
                    painter, _melanger("#D9AC74", "#B98550", rng.random()), xb, yb, 3.3
                )
                _disque(painter, "#B07B48", xb, yb, 1.2)

        # Banc et panneau des horaires
        for y in (-74, -66):
            _bloc(
                painter,
                x1 + 8,
                y,
                x1 + 50,
                y + 4.6,
                _pan(y, y + 5, self.couleur_bois),
                0.8,
            )
        for x in (x1 + 13, x1 + 45):
            _bloc(painter, x - 1.8, -62, x + 1.8, Y_PIED, fonce)
        _bloc(painter, x1 + 14, -112, x1 + 44, -84, "#F6ECD6", 0.8)
        _bloc(painter, x1 + 14, -112, x1 + 44, -105, self.couleur_accent, 0.8)
        for k in range(4):
            _trait(
                painter,
                "#8A6A4A",
                1.0,
                (x1 + 18, -100 + 4 * k),
                (x1 + 40, -100 + 4 * k),
            )

        # Poteaux à goussets
        for x in (x2 - 4, x1 + 57):
            _bloc(
                painter,
                x - 3.6,
                -138,
                x + 3.6,
                Y_PIED + 3,
                _horizontal(
                    x - 3.6,
                    x + 3.6,
                    (0.0, _eclaircir(self.couleur_bois, 0.15)),
                    (1.0, _assombrir(self.couleur_bois, 0.25)),
                ),
            )
            _trait(painter, self.couleur_bois, 3.0, (x, -120), (x - 13, -136))

        # Toit à un pan
        pan = ((x1 - 2, -170), (x2 + 14, -134), (x2 + 14, -126), (x1 - 2, -160))
        _polygone(painter, _pan(-170, -126, self.couleur_toit), *pan)
        if self.avec_neige:
            couche = QPainterPath(QPointF(x1 - 2, -167))
            couche.lineTo(x1 - 2, -182)
            couche.cubicTo(
                QPointF(x1 + 40, -174), QPointF(x2 - 20, -154), QPointF(x2 + 6, -147)
            )
            couche.cubicTo(
                QPointF(x2 + 20, -143), QPointF(x2 + 20, -131), QPointF(x2 + 13, -130)
            )
            couche.cubicTo(
                QPointF(x2 - 14, -139), QPointF(x1 + 50, -150), QPointF(x1 - 2, -167)
            )
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(_vertical(-182, -130, (0.0, "#FFFFFF"), (1.0, "#D2DFEF")))
            painter.drawPath(couche)
            _dessiner_glacons(painter, rng, x2 - 16, x2 + 12, -127, 12)

    def peindre(self, painter: QPainter, x: float) -> None:
        """Dessine le chalet, dont le bord gauche est en `x`."""
        rng = random.Random(58)
        c = self.CENTRE
        painter.save()
        painter.translate(x, 0.0)

        _bloc(
            painter,
            self.GAUCHE - 8,
            Y_PIED - 2,
            self.LARGEUR_CHALET,
            Y_PIED + 7,
            _vertical(
                Y_PIED - 2,
                Y_PIED + 7,
                (0.0, QColor(24, 26, 44, 105)),
                (1.0, QColor(24, 26, 44, 0)),
            ),
        )

        self._cheminee(painter, rng, c + 66)
        self._auvent(painter, rng)
        self._mur_pierre(painter, rng)
        self._mur_bois(painter)

        # Ouvertures alignées d'un étage à l'autre
        for dx in (-70.0, 70.0):
            self._fenetre(painter, rng, c + dx, 14, -104, -74)
            self._fenetre(painter, rng, c + dx, 14, -180, -148)
        self._fenetre(painter, rng, c, 13, -182, -148)
        self._porte(painter, c, 19, -104)

        # Horloge du pignon, entre deux rosaces
        _disque(painter, self.couleur_bois_fonce, c, -222, 16)
        _disque(painter, "#FFFDF5", c, -222, 13)
        maintenant = datetime.now()
        minute = maintenant.minute / 60
        for k in range(12):
            a = k * math.pi / 6
            _trait(
                painter,
                "#3A2A1E",
                1.2 if k % 3 == 0 else 0.7,
                (c + 9.8 * math.sin(a), -222 - 9.8 * math.cos(a)),
                (c + 11.8 * math.sin(a), -222 - 11.8 * math.cos(a)),
            )
        for tour, longueur, large in (
            ((maintenant.hour % 12 + minute) / 12, 6.4, 2.0),
            (minute, 9.6, 1.4),
        ):
            a = tour * 2 * math.pi
            _trait(
                painter,
                "#2A1E16",
                large,
                (c, -222),
                (c + longueur * math.sin(a), -222 - longueur * math.cos(a)),
            )
        for dx in (-34, 34):
            for k in range(6):
                a = k * math.pi / 3
                _disque(
                    painter,
                    "#FBEFD8",
                    c + dx + 4.6 * math.cos(a),
                    -212 + 4.6 * math.sin(a),
                    2.0,
                )
            _disque(painter, self.couleur_accent, c + dx, -212, 2.4)

        self._balcon(painter, rng)
        self._toit(painter, rng)

        painter.restore()


# 4 -- Mobilier du quai --------------------------------------------------------


def _dessiner_skis(painter: QPainter, x: float) -> None:
    """Râtelier de bois où attendent skis et bâtons."""
    pied = Y_PIED + 6
    for dx, haut, couleur in (
        (0, 62, "#D8432F"),
        (6, 62, "#D8432F"),
        (17, 58, "#2F78A8"),
        (23, 58, "#2F78A8"),
        (34, 64, "#E9B93E"),
        (40, 64, "#E9B93E"),
    ):
        ski = QPainterPath(QPointF(x + dx - 1.7, pied))
        ski.lineTo(x + dx - 1.7, pied - haut + 5)
        ski.quadTo(x + dx - 1.4, pied - haut, x + dx + 0.6, pied - haut - 2)
        ski.quadTo(x + dx + 1.8, pied - haut + 2, x + dx + 1.7, pied - haut + 6)
        ski.lineTo(x + dx + 1.7, pied)
        ski.closeSubpath()
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(_colonne(x + dx - 2, x + dx + 2, couleur))
        painter.drawPath(ski)
        _bloc(painter, x + dx - 2.2, pied - 28, x + dx + 2.2, pied - 21, "#2A3033", 0.6)
    for dx in (11.5, 28.5):
        _trait(painter, "#5B6569", 1.2, (x + dx, pied), (x + dx, pied - 46))
        _trait(painter, "#2A3033", 2.2, (x + dx, pied - 46), (x + dx, pied - 40))
        _disque(painter, "#2A3033", x + dx, pied - 4, 3, 1)
    for y in (pied - 40, pied - 13):
        _bloc(painter, x - 7, y, x + 47, y + 3.6, _pan(y, y + 4, "#8A5E3B"), 0.8)
    for dx in (-6, 46):
        _bloc(
            painter,
            x + dx - 2,
            pied - 46,
            x + dx + 2,
            pied + 1,
            _colonne(x + dx - 2, x + dx + 2, "#8A5E3B"),
            0.8,
        )


def _dessiner_lanterne(
    painter: QPainter, rng: random.Random, x: float, allumee: bool, neige: bool
) -> None:
    """Lanterne suspendue à une potence de bois."""
    pied = Y_NEZ - 10
    bois = "#6A4529"

    _disque(painter, QColor(40, 60, 90, 70), x + 3, pied, 10, 2.2)
    _bloc(painter, x - 3, -178, x + 3, pied, _colonne(x - 3, x + 3, bois), 0.8)
    _bloc(painter, x - 24, -174, x + 6, -169.5, _pan(-174, -169, bois), 0.8)
    _trait(painter, bois, 2.6, (x - 2, -154), (x - 15, -169))
    _trait(painter, "#2A3033", 1.2, (x - 19, -169), (x - 19, -162))

    if allumee:
        _halo(painter, "#FFCF80", x - 19, -151, 44, 150)
    verre = ("#FFF3C8", "#F6B95C") if allumee else ("#E6EEF0", "#A9BAC0")
    _bloc(
        painter,
        x - 25,
        -159,
        x - 13,
        -143,
        _vertical(-159, -143, (0.0, verre[0]), (1.0, verre[1])),
        1,
    )
    for xv in (x - 25, x - 19, x - 13):
        _trait(painter, "#2A3033", 1.2, (xv, -159), (xv, -143))
    _polygone(painter, "#2A3033", (x - 28, -158.5), (x - 19, -166), (x - 10, -158.5))
    _bloc(painter, x - 26.5, -144, x - 11.5, -141, "#2A3033", 0.6)

    if neige:
        _dessiner_neige(painter, rng, x - 24, x + 6, -173.6, 4.4)
        _dessiner_neige(painter, rng, x - 27, x - 11, -160, 3.6)


# 5 -- Panneau et signal -------------------------------------------------------


class PanneauGareMontagne:
    """
    Panneau de bois gravé, avec la plaque de progression.

    Les deux planches partagent la même poutre, la même hauteur et le même
    encadrement. Elles dépassent au-dessus du train à quai.
    """

    Y_HAUT = -206.0
    Y_BAS = -148.0
    LARGEUR_MAX = 296.0

    def __init__(
        self,
        couleur_bois: QColor | str = "#7E5433",
        couleur_bord: QColor | str = "#4B301D",
        couleur_texte: QColor | str = "#FFF6E2",
        avec_neige: bool = False,
    ):
        self.couleur_bois = QColor(couleur_bois)
        self.couleur_bord = QColor(couleur_bord)
        self.couleur_texte = QColor(couleur_texte)
        self.avec_neige = avec_neige

    def _planche(
        self,
        painter: QPainter,
        rng: random.Random,
        rect: QRectF,
        lignes: list,
        police: QFont,
    ) -> None:
        """Panneau de trois planches jointes, au texte clair."""
        x1, y1, x2, y2 = rect.left(), rect.top(), rect.right(), rect.bottom()

        # Chaînettes de suspension
        for x in (x1 + 16, x2 - 16):
            _trait(painter, "#2A3033", 1.8, (x, y1 - 10), (x, y1 + 2))

        _bloc(painter, x1 + 1.5, y1 + 2, x2 + 2.5, y2 + 3, QColor(20, 18, 34, 60), 5)
        _bloc(painter, x1, y1, x2, y2, self.couleur_bord, 5)
        haut = (y2 - y1 - 6) / 3
        for k in range(3):
            y = y1 + 3 + k * haut
            ton = _melanger(self.couleur_bois, "#B07C4C", (0.24, 0.05, 0.15)[k])
            _bloc(painter, x1 + 3, y, x2 - 3, y + haut - 0.6, _pan(y, y + haut, ton), 2)
            for _ in range(round((x2 - x1) / 26)):
                xv, yv = rng.uniform(x1 + 8, x2 - 34), y + rng.uniform(3, haut - 3)
                _trait(
                    painter,
                    _avec_alpha(self.couleur_bord, 70),
                    0.8,
                    (xv, yv),
                    (xv + rng.uniform(10, 24), yv),
                )
        for x in (x1 + 8.5, x2 - 8.5):
            for y in (y1 + 8.5, y2 - 8.5):
                _disque(painter, "#2A3033", x, y, 1.4)
        _ecrire(
            painter,
            rect.translated(0.9, 1.3),
            lignes,
            police,
            _avec_alpha(self.couleur_bord, 220),
        )
        _ecrire(painter, rect, lignes, police, self.couleur_texte)

    def peindre(
        self, painter: QPainter, centre: float, nom: str, progression: str | None
    ) -> None:
        """Dessine l'ensemble, centré sur l'abscisse `centre`."""
        rng = random.Random(77)
        haut, bas = self.Y_HAUT, self.Y_BAS
        lignes, police, occupee = _ajuster_texte(
            nom, "Segoe UI", self.LARGEUR_MAX - 34, 44, 31
        )
        large = max(168.0, occupee + 38)
        cote = 72.0 if progression else 0.0
        ecart = 9.0 if progression else 0.0
        x1 = centre - (large + ecart + cote) / 2
        x2 = x1 + large + ecart + cote

        # Portique de rondins
        for x in (x1 - 6, x2 + 6):
            _disque(painter, QColor(40, 60, 90, 70), x + 3, Y_NEZ - 9, 11, 2.2)
            _bloc(
                painter,
                x - 4.6,
                haut - 24,
                x + 4.6,
                Y_NEZ - 9,
                _colonne(x - 4.6, x + 4.6, self.couleur_bois),
                1.6,
            )
            if self.avec_neige:
                _dessiner_neige(painter, rng, x - 9, x + 9, Y_NEZ - 8, 5)
        for x, sens in ((x1 - 6, 1), (x2 + 6, -1)):
            _trait(
                painter,
                self.couleur_bois,
                3.4,
                (x, haut + 10),
                (x + sens * 20, haut - 11),
            )
        _bloc(
            painter,
            x1 - 14,
            haut - 18,
            x2 + 14,
            haut - 9,
            _pan(haut - 18, haut - 9, self.couleur_bois),
            3,
        )
        for x in (x1 - 14, x2 + 14):
            _disque(painter, "#D9AC74", x, haut - 13.5, 2.4, 4.5)
        if self.avec_neige:
            _dessiner_neige(painter, rng, x1 - 14, x2 + 14, haut - 17.4, 7)

        self._planche(painter, rng, QRectF(x1, haut, large, bas - haut), lignes, police)
        if progression:
            lignes, police, _ = _ajuster_texte(
                progression, "Segoe UI", cote - 20, 44, 27
            )
            self._planche(
                painter, rng, QRectF(x2 - cote, haut, cote, bas - haut), lignes, police
            )


class SignalMontagne:
    """Signal lumineux à trois feux, sur un mât de quai."""

    COULEURS = (("rouge", "#E8453A"), ("orange", "#EFA52F"), ("vert", "#43B964"))

    def peindre(self, painter: QPainter, x: float, etat: str, neige: bool) -> None:
        """Dessine le signal au pied de `x` ; un état inconnu donne le rouge."""
        if etat not in dict(self.COULEURS):
            etat = "rouge"
        pied, metal = Y_NEZ - 9, "#2C3438"

        _disque(painter, QColor(40, 60, 90, 70), x + 3, pied, 10, 2.2)
        _bloc(
            painter, x - 7, pied - 5, x + 7, pied, _colonne(x - 7, x + 7, "#8C949A"), 1
        )
        _bloc(
            painter,
            x - 2.4,
            -140,
            x + 2.4,
            pied - 5,
            _colonne(x - 2.4, x + 2.4, "#7C868C"),
        )
        _bloc(painter, x - 13, -196, x + 13, -138, "#F4F6F7", 8)
        _bloc(painter, x - 11, -194, x + 11, -140, _pan(-194, -140, metal), 6.5)

        for k, (nom, couleur) in enumerate(self.COULEURS):
            y = -183 + 16 * k
            allume = nom == etat
            if allume:
                _halo(painter, couleur, x, y, 26, 150)
            _disque(painter, "#12171A", x, y, 6.6)
            _disque(
                painter,
                couleur if allume else _melanger(couleur, "#1B2226", 0.74),
                x,
                y,
                5.2,
            )
            if allume:
                _disque(painter, QColor(255, 255, 255, 170), x - 1.6, y - 1.8, 1.7)
            _trait(
                painter,
                "#0C1012",
                1.8,
                (x - 6.4, y - 2.5),
                (x - 4, y - 6.2),
                (x + 4, y - 6.2),
                (x + 6.4, y - 2.5),
            )

        if neige:
            _dessiner_neige(painter, random.Random(5), x - 12, x + 12, -194, 5)


# 6 -- Petite gare de montagne -------------------------------------------------


class GareMontagne:
    """
    Petite gare de montagne : un chalet, son auvent et un quai de pierre.

    Contrairement aux grandes gares, elle ne masque ni le paysage, ni les rails.
    Tout se trouve derrière le train : `peindre_avant` ne dessine rien.
    """

    masque_paysage = False
    masque_rails = False

    def __init__(
        self,
        couleur_quai: QColor | str = "#BDB3A5",
        couleur_bord_quai: QColor | str = "#DCD5CA",
        couleur_pierre: QColor | str = "#9A938C",
        lampes_allumees: bool = True,
        etat_feu: str = "rouge",
        avec_neige: bool = False,
    ):
        self.couleur_quai = QColor(couleur_quai)
        self.couleur_bord_quai = QColor(couleur_bord_quai)
        self.couleur_pierre = QColor(couleur_pierre)

        self.lampes_allumees = lampes_allumees
        self.etat_feu = etat_feu
        self.avec_neige = avec_neige

        self.chalet = ChaletGare(lampes_allumees=lampes_allumees, avec_neige=avec_neige)
        self.panneau = PanneauGareMontagne(avec_neige=avec_neige)
        self.signal = SignalMontagne()

    def largeur_recommandee(self, hauteur_scene: float) -> float:
        """Largeur idéale : la gare s'étend autant que la scène le permet."""
        return hauteur_scene * 3.4

    # --------------------------------------------------------------------------
    # Dessin arrière
    # --------------------------------------------------------------------------

    def _dessiner_quai(self, painter: QPainter, rng: random.Random) -> None:
        """Quai de pierre, déneigé au milieu, dont les bouts rejoignent le sol."""
        x1, x2, pente = 4.0, LARGEUR - 4.0, 36.0
        dessus = QColor("#EEF4FB") if self.avec_neige else self.couleur_quai

        _polygone(
            painter,
            _vertical(Y_PIED, Y_NEZ, (0.0, _assombrir(dessus, 0.10)), (1.0, dessus)),
            (x1, Y_PIED + 22),
            (x1 + pente, Y_PIED),
            (x2 - pente, Y_PIED),
            (x2, Y_PIED + 22),
            (x2, -8),
            (x2 - pente, Y_NEZ),
            (x1 + pente, Y_NEZ),
            (x1, -8),
        )

        # Traces de pas dans la neige, ou grain de la pierre
        grain = _avec_alpha(_assombrir(dessus, 0.25), 130)
        for _ in range(170 if self.avec_neige else 380):
            x, y = rng.uniform(x1 + pente, x2 - pente), rng.uniform(
                Y_PIED + 3, Y_NEZ - 5
            )
            if self.avec_neige:
                _disque(painter, QColor(150, 176, 208, 130), x, y, 2.0, 0.8)
            else:
                _disque(painter, grain, x, y, 1.1, 0.6)

        # Parement de pierres
        _polygone(
            painter,
            _pan(Y_NEZ, 2, _assombrir(self.couleur_pierre, 0.12)),
            (x1, -8),
            (x1 + pente, Y_NEZ),
            (x2 - pente, Y_NEZ),
            (x2, -8),
            (x2, 3),
            (x1, 3),
        )
        for rang, y in enumerate((-26.5, -17.5)):
            x = x1 + pente - (9 if rang else 0)
            while x < x2 - pente:
                large = rng.uniform(12, 27)
                ton = _melanger(
                    self.couleur_pierre,
                    rng.choice(("#C9BFB2", "#6A6560", "#8D98A4")),
                    rng.uniform(0.1, 0.5),
                )
                _bloc(
                    painter,
                    x + 0.6,
                    y,
                    min(x + large, x2 - pente) - 0.6,
                    y + 8.4,
                    _pan(y, y + 8, ton),
                    2.4,
                )
                x += large

        # Nez de quai
        for debut, fin in (
            ((x1, -8), (x1 + pente, Y_NEZ)),
            ((x2 - pente, Y_NEZ), (x2, -8)),
        ):
            _trait(
                painter,
                dessus if self.avec_neige else self.couleur_bord_quai,
                5.0,
                debut,
                fin,
            )
        _bloc(
            painter,
            x1 + pente,
            Y_NEZ - 3,
            x2 - pente,
            Y_NEZ + 2.6,
            _pan(Y_NEZ - 3, Y_NEZ + 3, self.couleur_bord_quai),
            0.6,
        )
        if self.avec_neige:
            x = x1 + pente
            while x < x2 - pente:
                large = min(rng.uniform(40, 130), x2 - pente - x)
                _dessiner_neige(
                    painter, rng, x, x + large, Y_NEZ - 0.6, rng.uniform(3.4, 5.2)
                )
                x += large + (rng.uniform(6, 26) if rng.random() < 0.5 else 0)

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
        neige = self.avec_neige
        _ouvrir_repere(painter, rect, y_rail)

        # Arrière-plan : sapins et congères qui relient la gare au paysage
        for x, taille in ((94, 128), (490, 112), (972, 108)):
            _dessiner_sapin(painter, rng, x, Y_PIED + 4, taille, neige)
        if neige:
            for x1, x2, haut in ((26, 128, 9), (468, 700, 8), (720, 962, 10)):
                _dessiner_neige(painter, rng, x1, x2, Y_PIED + 3, haut)

        self._dessiner_quai(painter, rng)
        self.chalet.peindre(painter, 84.0)

        _dessiner_skis(painter, 66)
        _dessiner_lanterne(painter, rng, 950, self.lampes_allumees, neige)
        _dessiner_sapin(painter, rng, 30, Y_NEZ + 8, 92, neige)

        # Congères au pied des deux pentes
        if neige:
            _dessiner_neige(painter, rng, -2, 46, -5, 13)
            _dessiner_neige(painter, rng, LARGEUR - 46, LARGEUR + 2, -5, 13)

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

        _ouvrir_repere(painter, rect, y_rail)
        self.panneau.peindre(painter, 664.0, nom_pays, progression)
        self.signal.peindre(painter, 896, self.etat_feu, self.avec_neige)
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

    def peindre_avant(self, painter: QPainter, rect: QRectF, **kwargs) -> None:
        """Ne dessine rien devant le train afin de ne rien masquer."""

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
        """Dessine la gare complète."""
        self.peindre_arriere(
            painter=painter, rect=rect, nom_pays=nom_pays, i=i, n=n, y_rail=y_rail
        )
