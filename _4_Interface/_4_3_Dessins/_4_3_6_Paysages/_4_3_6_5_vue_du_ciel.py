################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_6_Paysages                                    #
# 4.3.6.5 – Fonctions de dessin d'un paysage vu du ciel                        #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import math
import random

from PyQt6.QtCore import QLineF, QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QBrush,
    QColor,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPolygonF,
    QRadialGradient,
    QTransform,
)


# 1 -- Repère et fonctions utilitaires -----------------------------------------


# Le paysage est une bande vue à la verticale, éclairée par le coin supérieur
# gauche : toutes les ombres partent donc vers la droite et vers le bas. Son bord
# droit se raccorde à son bord gauche, ce qui permet de le répéter sans fin.
HAUTEUR = 42.0
LONGUEUR = 2700.0

# Les deux aéroports ne se répètent pas : l'un précède le paysage, l'autre le clôt.
LONGUEUR_DEPART = 430.0
LONGUEUR_ARRIVEE = 640.0
Y_PISTE = HAUTEUR / 2

# À l'arrivée, le milieu de l'avion s'arrête à `X_STATIONNEMENT`. Les autres
# repères en découlent : son nez, sa porte avant et la façade de l'aérogare.
X_STATIONNEMENT = 462.0
X_NEZ = X_STATIONNEMENT + 16.0
X_PORTE = X_STATIONNEMENT + 11.4
X_AEROGARE = X_NEZ + 14.0
Y_ROTONDE = 8.0

# Pompiers qui saluent l'avion d'une arche d'eau.
X_POMPIERS = 408.0
Y_POMPIERS = (2.0, HAUTEUR - 2.0)

OMBRE = QColor(28, 44, 50, 80)
HERBE = "#9DBE7C"
SABLE = "#EED9A8"
ROUTE = "#D9D3C6"
BORD_ROUTE = "#A9A596"
VOITURES = ("#D9483B", "#F4F4F0", "#2F6F9F", "#F0B73F", "#3B444C")


def _polygone(points: list[tuple]) -> QPolygonF:
    return QPolygonF([QPointF(x, y) for x, y in points])


def _courbe(points: list[tuple], ferme: bool = False) -> QPainterPath:
    """Courbe souple passant près de tous les points."""

    if ferme:
        points = [points[-1], *points, points[0]]

    milieux = [
        ((x1 + x2) / 2, (y1 + y2) / 2) for (x1, y1), (x2, y2) in zip(points, points[1:])
    ]
    if not ferme:
        milieux = [points[0], *milieux[1:-1], points[-1]]

    chemin = QPainterPath(QPointF(*milieux[0]))
    for point, milieu in zip(points[1:-1], milieux[1:]):
        chemin.quadTo(*point, *milieu)
    if ferme:
        chemin.closeSubpath()
    return chemin


def _tache(
    alea: random.Random, x: float, y: float, rx: float, ry: float, relief: float = 0.2
) -> QPainterPath:
    """Contour arrondi et irrégulier : île, lac, bosquet."""

    n = 11
    points = []
    for i in range(n):
        angle = 2 * math.pi * i / n
        r = 1.0 + alea.uniform(-relief, relief)
        points.append((x + rx * r * math.cos(angle), y + ry * r * math.sin(angle)))
    return _courbe(points, ferme=True)


def _remplir(painter: QPainter, pinceau: QBrush | QColor | str, forme) -> None:
    """Remplit un rectangle, un polygone ou un contour, sans bordure."""

    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(pinceau) if isinstance(pinceau, str) else pinceau)
    if isinstance(forme, QPainterPath):
        painter.drawPath(forme)
    elif isinstance(forme, QPolygonF):
        painter.drawPolygon(forme)
    else:
        painter.drawRect(forme)


def _disque(
    painter: QPainter, pinceau, x: float, y: float, rx: float, ry: float | None = None
) -> None:
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(pinceau) if isinstance(pinceau, str) else pinceau)
    painter.drawEllipse(QPointF(x, y), rx, rx if ry is None else ry)


def _tracer(
    painter: QPainter,
    couleur: QColor | str,
    epaisseur: float,
    chemin: QPainterPath | list[tuple],
    tirets: tuple | None = None,
) -> None:
    """Trace un contour, ou une ligne brisée donnée par ses points."""

    stylo = QPen(QColor(couleur), epaisseur)
    stylo.setCapStyle(Qt.PenCapStyle.FlatCap)
    stylo.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    if tirets:
        stylo.setDashPattern(tirets)
    painter.setPen(stylo)
    painter.setBrush(Qt.BrushStyle.NoBrush)

    if isinstance(chemin, QPainterPath):
        painter.drawPath(chemin)
    else:
        painter.drawPolyline(_polygone(chemin))


def y_route(x: float) -> float:
    """
    Tracé de la route qui parcourt tout le paysage. Elle est droite dans la ville
    et retrouve sa position de départ au bout de la bande.
    """

    t = 2 * math.pi * x / LONGUEUR
    ecart = abs((x - 1770.0) / 200.0)
    souplesse = max(0.0, min(1.0, ecart - 0.8))
    return 26.0 + souplesse * (4.6 * math.sin(7 * t) + 2.2 * math.sin(17 * t + 1.0))


def _segment_route(x1: float, x2: float) -> QPainterPath:
    n = max(2, round((x2 - x1) / 8))
    return _courbe(
        [(x, y_route(x)) for x in (x1 + (x2 - x1) * i / n for i in range(n + 1))]
    )


# 2 -- Petits éléments ---------------------------------------------------------


def _arbre(
    painter: QPainter, x: float, y: float, r: float, couleur: str = "#5F8F54"
) -> None:
    """Arbre vu d'en haut : ombre, couronne et reflet du soleil."""

    teinte = QColor(couleur)
    _disque(painter, OMBRE, x + 0.55 * r, y + 0.6 * r, r)
    _disque(painter, teinte.darker(118), x, y, r)
    _disque(painter, teinte.lighter(118), x - 0.25 * r, y - 0.28 * r, 0.62 * r)


def _maison(
    painter: QPainter,
    x: float,
    y: float,
    l: float,
    h: float,
    angle: float = 0.0,
    couleur: str = "#CE7350",
) -> None:
    """Toit à deux pans, éclairé d'un côté, avec sa cheminée."""

    teinte = QColor(couleur)

    painter.save()
    painter.translate(x, y)
    painter.save()
    painter.translate(1.0, 1.2)
    painter.rotate(angle)
    _remplir(painter, OMBRE, QRectF(-l / 2, -h / 2, l, h))
    painter.restore()
    painter.rotate(angle)
    _remplir(painter, teinte.lighter(114), QRectF(-l / 2, -h / 2, l, h / 2))
    _remplir(painter, teinte.darker(116), QRectF(-l / 2, 0, l, h / 2))
    _remplir(painter, "#F3E6D4", QRectF(l * 0.18, -h * 0.3, 0.8, 0.8))
    painter.restore()


def _voiture(
    painter: QPainter, x: float, y: float, couleur: str, angle: float = 0.0
) -> None:
    painter.save()
    painter.translate(x, y)
    painter.rotate(angle)
    _remplir(painter, OMBRE, QRectF(-1.2, -0.3, 3.0, 1.5))
    painter.setBrush(QColor(couleur))
    painter.drawRoundedRect(QRectF(-1.5, -0.75, 3.0, 1.5), 0.5, 0.5)
    _remplir(painter, QColor(40, 55, 66, 190), QRectF(0.1, -0.55, 0.7, 1.1))
    painter.restore()


def _sillage(painter: QPainter, x: float, y: float, l: float, h: float) -> None:
    """Traînée d'écume derrière un bateau qui va vers la droite."""

    ecume = QLinearGradient(x - l, 0, x, 0)
    ecume.setColorAt(0.0, QColor(255, 255, 255, 0))
    ecume.setColorAt(1.0, QColor(255, 255, 255, 165))
    _remplir(
        painter,
        QBrush(ecume),
        _polygone([(x, y - h * 0.3), (x - l, y - h), (x - l, y + h), (x, y + h * 0.3)]),
    )


def _coque(
    painter: QPainter, x: float, y: float, l: float, h: float, couleur: str
) -> None:
    """Coque vue d'en haut, étrave à droite."""

    coque = QPainterPath(QPointF(x - l / 2, y - h / 2))
    coque.lineTo(x + l * 0.18, y - h / 2)
    coque.quadTo(x + l * 0.42, y - h * 0.4, x + l / 2, y)
    coque.quadTo(x + l * 0.42, y + h * 0.4, x + l * 0.18, y + h / 2)
    coque.lineTo(x - l / 2, y + h / 2)
    coque.closeSubpath()
    _remplir(painter, QColor(12, 50, 70, 80), coque.translated(1.0, 1.2))
    _remplir(painter, couleur, coque)


def _voilier(painter: QPainter, x: float, y: float, l: float, voile: str) -> None:
    _sillage(painter, x - l * 0.4, y, l * 1.6, l * 0.16)
    _coque(painter, x, y, l, l * 0.32, "#FBF7EC")
    _remplir(painter, "#C79A66", QRectF(x - l * 0.36, y - l * 0.09, l * 0.5, l * 0.18))
    _remplir(
        painter,
        voile,
        _polygone([(x + l * 0.18, y), (x - l * 0.42, y - l * 0.36), (x - l * 0.34, y)]),
    )
    _remplir(
        painter,
        QColor(voile).lighter(118),
        _polygone([(x + l * 0.46, y), (x + l * 0.02, y - l * 0.30), (x + l * 0.2, y)]),
    )


def _baigneurs(painter: QPainter, alea: random.Random, places: list[tuple]) -> None:
    """Parasols rayés, chacun avec sa serviette."""

    couleurs = ("#E4604E", "#3E8FA3", "#EDB13F", "#D76C96", "#5B9B6B")
    for i, (x, y) in enumerate(places):

        painter.save()
        painter.translate(x + 2.5, y + 1.2)
        painter.rotate(alea.uniform(-35, 35))
        _remplir(painter, couleurs[(i + 2) % 5], QRectF(-1.1, -0.6, 2.4, 1.2))
        painter.restore()

        r = 1.75
        _disque(painter, OMBRE, x + 0.8, y + 0.9, r)
        _disque(painter, "#FFF9EC", x, y, r)
        painter.setBrush(QColor(couleurs[i % 5]))
        for k in range(4):
            painter.drawPie(QRectF(x - r, y - r, 2 * r, 2 * r), k * 1440, 720)


# 3 -- Campagne, rivière et village --------------------------------------------


def _dessiner_prairies(painter: QPainter, alea: random.Random) -> None:
    """Fond herbeux nuancé, qui se raccorde d'un bout à l'autre."""

    _remplir(painter, HERBE, QRectF(0, 0, LONGUEUR, HAUTEUR))

    for _ in range(170):
        x, y = alea.uniform(0, LONGUEUR), alea.uniform(0, HAUTEUR)
        rx, ry = alea.uniform(14, 40), alea.uniform(5, 13)
        couleur = QColor(alea.choice(("#8DB36E", "#A9C785", "#B4CC8A", "#95BA79")))
        couleur.setAlpha(110)
        for decalage in (-LONGUEUR, 0.0, LONGUEUR):
            if -rx < x + decalage < LONGUEUR + rx:
                _disque(painter, couleur, x + decalage, y, rx, ry)


def _dessiner_champ(
    painter: QPainter, coins: list[tuple], couleur: str, pente: float, pas: float
) -> None:
    """Parcelle rayée par ses sillons."""

    contour = QPainterPath()
    contour.addPolygon(_polygone(coins))
    contour.closeSubpath()
    teinte = QColor(couleur)
    _remplir(painter, teinte, contour)

    x1, x2 = min(x for x, _ in coins), max(x for x, _ in coins)
    painter.save()
    painter.setClipPath(contour)
    painter.setPen(QPen(teinte.darker(113), pas * 0.42))
    n = int((x2 - x1 + 2 * HAUTEUR) / pas) + 1
    painter.drawLines(
        [
            QLineF(x, -2, x + pente * (HAUTEUR + 4), HAUTEUR + 2)
            for x in (x1 - HAUTEUR + k * pas for k in range(n))
        ]
    )
    painter.restore()
    _tracer(painter, QColor(92, 124, 74, 130), 0.6, [*coins, coins[0]])


def _dessiner_champs(
    painter: QPainter, bords: list[tuple], couleurs_haut: str, couleurs_bas: str
) -> None:
    """
    Parcelles de part et d'autre de la route. `bords` donne l'abscisse de chaque
    limite en haut et en bas de la bande, et chaque lettre désigne une culture.
    """

    cultures = {
        "b": ("#E8CD82", 0.25, 2.4),  # blé
        "c": ("#EFD957", -0.3, 3.0),  # colza
        "l": ("#A995CF", 0.0, 2.6),  # lavande
        "m": ("#7FA95E", 0.1, 2.2),  # maïs
        "t": ("#C39A71", -0.15, 2.8),  # terre labourée
        "p": ("#A8CB83", 0.4, 5.0),  # prairie
    }

    for i, ((h1, b1), (h2, b2)) in enumerate(zip(bords, bords[1:])):

        # Limite gauche et limite droite, coupées à la hauteur de la route.
        def bord(haut: float, bas: float, y: float) -> tuple:
            return haut + (bas - haut) * y / HAUTEUR, y

        for couleurs, dessus in ((couleurs_haut, True), (couleurs_bas, False)):
            if couleurs[i] == ".":
                continue
            couleur, pente, pas = cultures[couleurs[i]]
            marge = -3.4 if dessus else 3.4
            y1, y2 = y_route((h1 + b1) / 2) + marge, y_route((h2 + b2) / 2) + marge
            fond = -1.0 if dessus else HAUTEUR + 1.0
            # Le bord qui longe la route en suit la courbe.
            g, d = bord(h1, b1, y1)[0] + 0.8, bord(h2, b2, y2)[0] - 0.8
            long_route = [
                (x, y_route(x) + marge) for x in (g + (d - g) * k / 6 for k in range(7))
            ]
            coins = [
                (bord(h1, b1, fond)[0] + 0.8, fond),
                *long_route,
                (bord(h2, b2, fond)[0] - 0.8, fond),
            ]
            _dessiner_champ(painter, coins, couleur, pente, pas)


def _dessiner_montgolfiere(painter: QPainter, x: float, y: float, r: float) -> None:
    """Montgolfière vue d'en haut, dont l'ombre est loin sur le sol."""

    _disque(painter, OMBRE, x + 11, y + 9, r * 0.9)
    zone = QRectF(x - r, y - r, 2 * r, 2 * r)
    couleurs = ("#E4604E", "#FFF4DC", "#F0B23E", "#FFF4DC")
    painter.setPen(Qt.PenStyle.NoPen)
    for k in range(16):
        painter.setBrush(QColor(couleurs[k % 4]))
        painter.drawPie(zone, k * 360, 360)

    volume = QRadialGradient(x - r * 0.35, y - r * 0.4, r * 1.5)
    volume.setColorAt(0.0, QColor(255, 255, 255, 95))
    volume.setColorAt(0.5, QColor(255, 255, 255, 0))
    volume.setColorAt(1.0, QColor(60, 30, 20, 120))
    _disque(painter, QBrush(volume), x, y, r)
    _disque(painter, "#B9473A", x, y, r * 0.16)


def _dessiner_campagne(painter: QPainter, alea: random.Random) -> None:
    """Champs, ferme, tracteur, troupeau et montgolfière."""

    bords = [
        (10, 5),
        (70, 58),
        (132, 124),
        (196, 206),
        (262, 256),
        (338, 330),
        (402, 414),
    ]
    bords += [(470, 462), (528, 520)]
    _dessiner_champs(painter, bords, "pbpctlbm", "tmtbpcpt")
    _dessiner_champs(painter, [(1580, 1574), (1620, 1618)], "m", "b")
    _dessiner_champs(painter, [(2640, 2632), (2694, 2690)], "l", "p")

    # Haies plantées le long de certaines limites.
    for haut, bas, y1, y2 in (
        (132, 124, 0, 20),
        (262, 256, 30, 42),
        (338, 330, 0, 19),
        (470, 462, 0, 42),
    ):
        y = y1 + 1.0
        while y < y2:
            x = haut + (bas - haut) * y / HAUTEUR
            if abs(y - y_route(x)) > 4.5:
                _arbre(painter, x, y, alea.uniform(1.5, 2.2))
            y += alea.uniform(2.6, 3.8)

    # Bottes de paille, alignées dans le blé coupé.
    for x, y in ((84, 6), (92, 12), (100, 5), (108, 13), (117, 7)):
        _disque(painter, OMBRE, x + 0.7, y + 0.8, 1.3)
        _disque(painter, "#F7E3A6", x, y, 1.3)
        _disque(painter, "#D9B768", x, y, 0.5)

    # Ferme : corps de logis, grange, silos et cour.
    _remplir(painter, "#DDCBA5", _tache(alea, 232, 36, 14, 6.5, 0.12))
    _maison(painter, 226, 37, 10, 5.4, 0, "#B7523F")
    _maison(painter, 239, 35, 5, 8.4, 0, "#8C6A57")
    for y in (33.5, 37.5):
        _disque(painter, OMBRE, 247.2, y + 1.2, 1.7)
        _disque(painter, "#D3DADD", 246, y, 1.7)
        _disque(painter, "#F1F4F5", 245.6, y - 0.4, 0.8)

    # Troupeau de moutons dans la prairie.
    for _ in range(13):
        x, y = alea.uniform(142, 186), alea.uniform(4, 17)
        _disque(painter, OMBRE, x + 0.4, y + 0.5, 0.95, 0.7)
        _disque(painter, "#FFFDF5", x, y, 0.95, 0.7)

    # Tracteur et terre fraîchement retournée derrière lui.
    _remplir(painter, "#A67D57", QRectF(276, 9.6, 26, 3.6))
    _remplir(painter, OMBRE, QRectF(302.6, 9.6, 5.0, 4.0))
    _remplir(painter, "#3C4650", QRectF(302.0, 9.0, 2.0, 4.6))
    _remplir(painter, "#C94A3B", QRectF(302.6, 10.1, 4.6, 2.4))
    _remplir(painter, "#F2E9DA", QRectF(303.0, 10.4, 1.5, 1.8))

    _dessiner_montgolfiere(painter, 432, 11, 7.0)


def _dessiner_riviere(painter: QPainter) -> None:
    """Rivière qui coupe la bande de haut en bas, avec sa péniche."""

    axe = _courbe([(562, -8), (563, 4), (570, 15), (582, 25), (590, 36), (593, 50)])
    _tracer(painter, "#C9C08F", 21.0, axe)
    _tracer(painter, "#6FB4C6", 18.0, axe)
    _tracer(painter, "#86C6D4", 11.0, axe)
    _tracer(painter, QColor(255, 255, 255, 80), 0.7, axe.translated(3, 0), (5, 9))

    painter.save()
    painter.translate(567, 9)
    painter.rotate(62)
    _sillage(painter, -5, 0, 9, 2.2)
    _coque(painter, 0, 0, 13, 4.0, "#5A4638")
    _remplir(painter, "#C98B57", QRectF(-3.0, -1.2, 6.6, 2.4))
    _remplir(painter, "#F6EEDC", QRectF(-5.8, -1.3, 2.2, 2.6))
    painter.restore()


def _dessiner_pont(painter: QPainter) -> None:
    """Pont de pierre qui porte la route au-dessus de la rivière."""

    tablier = _segment_route(568, 604)
    _tracer(painter, QColor(20, 60, 74, 95), 6.4, tablier.translated(1.0, 2.0))
    _tracer(painter, "#B7A992", 6.6, tablier)
    _tracer(painter, "#E4DCCB", 4.4, tablier)


def _dessiner_village(painter: QPainter, alea: random.Random) -> None:
    """Village groupé autour de son église et de sa place."""

    # Ruelles et place centrale.
    for points in (
        [(660, y_route(660)), (668, 12), (690, -2)],
        [(742, y_route(742)), (740, 10), (748, -2)],
        [(790, y_route(790)), (800, 34), (806, 44)],
        [(700, y_route(700)), (706, 34), (700, 44)],
    ):
        _tracer(painter, ROUTE, 2.4, _courbe(points))
    _remplir(painter, "#E6DCC6", QRectF(746, 6.5, 26, 13))
    _disque(painter, "#B9AE98", 766, 13, 2.4)
    _disque(painter, "#7CC0D2", 766, 13, 1.7)
    _disque(painter, "#EAF6F8", 766, 13, 0.6)

    # Église : nef et transept d'ardoise, clocher dont l'ombre s'allonge.
    _remplir(painter, OMBRE, _polygone([(746, 14), (760, 25), (762, 23), (750, 11)]))
    _maison(painter, 754, 12.4, 13, 5.0, 0, "#6E7C8C")
    _maison(painter, 756, 12.4, 4.4, 9.6, 0, "#7A8898")
    _remplir(painter, "#8794A3", _polygone([(745, 10), (750, 10), (747.5, 12.4)]))
    _remplir(painter, "#5C6978", _polygone([(750, 10), (750, 15), (747.5, 12.4)]))
    _remplir(painter, "#4E5A68", _polygone([(745, 15), (750, 15), (747.5, 12.4)]))
    _remplir(painter, "#75828F", _polygone([(745, 10), (745, 15), (747.5, 12.4)]))
    _disque(painter, "#F2C75B", 747.5, 12.4, 0.6)

    toits = ("#CE7350", "#D98760", "#BC6245", "#D27C5C", "#C9694A")
    maisons = [
        # Le long de la route, puis dans les ruelles.
        *((x, -6.6, -4) for x in (638, 650, 680, 692, 704, 718, 730)),
        *((x, 6.6, 3) for x in (644, 657, 672, 686, 716, 730, 744, 758, 773)),
        *((x, -6.8, 0) for x in (784, 797, 811)),
        *((x, 6.4, 5) for x in (816, 829)),
    ]
    for x, ecart, angle in maisons:
        _maison(
            painter,
            x,
            y_route(x) + ecart,
            alea.uniform(6.6, 8.6),
            alea.uniform(4.8, 5.8),
            angle + alea.uniform(-6, 6),
            alea.choice(toits),
        )
    for x, y, angle in ((658, 6, 80), (680, 5, 78), (700, 5, 4), (722, 4, -8)):
        _maison(painter, x, y, 7.4, 5.2, angle, alea.choice(toits))
    for x, y, angle in ((786, 6, 90), (802, 5, 6), (724, 39, 4), (752, 38.6, -5)):
        _maison(painter, x, y, 7.4, 5.2, angle, alea.choice(toits))

    # Piscine et potagers.
    painter.setPen(QPen(QColor("#F6EFDF"), 0.9))
    painter.setBrush(QColor("#5FC3DC"))
    painter.drawRoundedRect(QRectF(818, 4.5, 8.0, 4.4), 1.2, 1.2)
    for x in (690, 761):
        for k in range(4):
            _remplir(
                painter, ("#7FAE5A", "#A8805A")[k % 2], QRectF(x + 2 * k, 36.6, 1.6, 6)
            )

    for x, y in (
        *((634, 5), (644, 9), (712, 9), (733, 17), (776, 4), (778, 18), (812, 14)),
        *((834, 10), (842, 18), (838, 38), (662, 40), (786, 39), (640, 40), (852, 7)),
    ):
        _arbre(painter, x, y, alea.uniform(1.7, 2.6))


# 4 -- Château, forêt et montagnes ---------------------------------------------


def _dessiner_chateau(painter: QPainter, alea: random.Random) -> None:
    """Vignoble, puis château entouré de douves et jardin à la française."""

    # Rangs de vigne, au-dessus et au-dessous de la route.
    for x1, x2, dessus in ((868, 916, True), (872, 938, False)):
        y1, y2 = (0, y_route(890) - 4) if dessus else (y_route(890) + 4, HAUTEUR)
        _remplir(painter, "#C7B07C", QRectF(x1, y1, x2 - x1, y2 - y1))
        for k in range(int((x2 - x1) / 3.4)):
            x = x1 + 1.8 + 3.4 * k
            _tracer(painter, OMBRE, 1.3, [(x + 0.8, y1), (x + 0.8, y2)])
            _tracer(painter, "#6C9A4E", 1.5, [(x, y1), (x, y2)], (1.1, 0.35))

    # Douves, cour et corps de logis en U, avec quatre tours.
    _remplir(painter, "#79BCCB", QRectF(928, -4, 34, 23))
    _remplir(painter, "#E9DEC6", QRectF(931.5, -4, 27, 19.5))
    for zone, angle in (((945, 12.2), 0), ((935, 4), 90), ((955, 4), 90)):
        _maison(painter, *zone, 22 if angle == 0 else 17, 5.4, angle, "#6F7F90")
    for x in (934.5, 955.5):
        _disque(painter, OMBRE, x + 1.4, 14.2, 3.2)
        _disque(painter, "#5F6E7E", x, 12.6, 3.2)
        _disque(painter, "#8FA0AF", x - 0.8, 11.8, 1.6)
    _remplir(painter, "#CDBE9F", QRectF(943.5, 15.0, 3.2, y_route(945) - 16))

    # Parterres taillés et ifs du jardin.
    for x in (968, 982):
        for y in (3, 12):
            _remplir(painter, "#78A95B", QRectF(x, y, 11, 6.6))
            _remplir(painter, "#E8D9B8", QRectF(x + 1.4, y + 1.3, 8.2, 4.0))
            _disque(painter, alea.choice(("#D9607A", "#EDB13F")), x + 5.5, y + 3.3, 1.5)
    for x in (966, 980.5, 995):
        for y in (2, 10.6, 19):
            _arbre(painter, x, y, 1.1, "#4F7F4A")


def _dessiner_foret(painter: QPainter, alea: random.Random) -> None:
    """Forêt mêlée, avec son lac, son ponton et quelques tentes."""

    lac = _tache(alea, 1098, 12, 21, 8.2, 0.14)
    _remplir(painter, "#C7BE8D", lac)
    painter.save()
    painter.setClipPath(lac)
    _remplir(painter, "#5FA9BE", lac.translated(0.6, 1.0))
    _remplir(painter, "#7CC1D0", _tache(alea, 1094, 10.5, 14, 4.6, 0.1))
    painter.restore()

    # Clairière du campement.
    _remplir(painter, "#C9D29A", _tache(alea, 1136, 35, 15, 5.6, 0.12))

    verts = ("#4E8250", "#5B8E54", "#477A52", "#6C9A55", "#83A552", "#C79A4B")
    arbres = []
    while len(arbres) < 430:
        x, y = alea.uniform(1006, 1212), alea.uniform(-1, HAUTEUR + 1)
        # La lisière est plus clairsemée que le cœur de la forêt.
        dedans = min(1.0, (x - 1006) / 34, (1212 - x) / 30)
        if alea.random() > dedans or abs(y - y_route(x)) < 4.2:
            continue
        if ((x - 1098) / 24) ** 2 + ((y - 12) / 10.5) ** 2 < 1:
            continue
        if ((x - 1136) / 16) ** 2 + ((y - 35) / 6.4) ** 2 < 1:
            continue
        arbres.append((y, x))
    for y, x in sorted(arbres):
        poids = (24, 24, 20, 16, 10, 4)
        _arbre(painter, x, y, alea.uniform(1.9, 3.1), alea.choices(verts, poids)[0])

    # Ponton, barque et nénuphars.
    _remplir(painter, "#A87C50", QRectF(1110, 14.4, 8.5, 1.5))
    painter.save()
    painter.translate(1092, 13)
    painter.rotate(-18)
    _coque(painter, 0, 0, 7, 2.7, "#B5653F")
    _remplir(painter, "#E8C48C", QRectF(-2.4, -0.7, 3.4, 1.4))
    _remplir(painter, "#F4EBDA", QRectF(-0.4, -3.4, 0.6, 6.8))
    painter.restore()

    # Tentes vues d'en haut, autour du feu.
    for x, y, angle, couleur in (
        (1128, 34, 20, "#E98A3C"),
        (1144, 35, -25, "#3F9AA8"),
        (1137, 38.5, 90, "#D9B23C"),
    ):
        _maison(painter, x, y, 5.6, 4.2, angle, couleur)
    _disque(painter, "#6E6256", 1136, 32.6, 1.3)
    _disque(painter, "#FF9A3C", 1136, 32.6, 0.8)


def _dessiner_sommet(
    painter: QPainter,
    alea: random.Random,
    x: float,
    y: float,
    rx: float,
    ry: float,
    neige: float,
) -> None:
    """
    Montagne vue d'en haut : des arêtes rayonnent autour du sommet, et chaque
    versant est plus ou moins clair selon qu'il regarde ou non le soleil.
    `neige` est la part du versant enneigée, de 0 à 1.
    """

    n = 2 * alea.randint(6, 8)
    depart = alea.uniform(0, math.pi)
    contour = []
    for k in range(n):
        # Arêtes et ravins alternent : les ravins remontent vers le sommet.
        angle = depart + 2 * math.pi * (k + alea.uniform(-0.22, 0.22)) / n
        portee = alea.uniform(0.92, 1.12) if k % 2 else alea.uniform(0.66, 0.80)
        contour.append((angle, portee))

    versants = []
    for k, ((a1, p1), (a2, p2)) in enumerate(zip(contour, contour[1:] + contour[:1])):
        a2 += 2 * math.pi if a2 < a1 else 0.0
        milieu = (a1 + a2) / 2
        # Le versant penche vers le ravin voisin autant que vers la vallée.
        orientation = milieu + (0.95 if k % 2 else -0.95)
        lumiere = math.cos(orientation - 1.25 * math.pi)
        versants.append((a1, p1, a2, p2, lumiere))

    def facette(a1: float, r1: float, a2: float, r2: float) -> QPolygonF:
        return _polygone(
            [
                (x, y),
                (x + rx * r1 * math.cos(a1), y + ry * r1 * math.sin(a1)),
                (x + rx * r2 * math.cos(a2), y + ry * r2 * math.sin(a2)),
            ]
        )

    ombre = QPainterPath()
    for a1, p1, a2, p2, _ in versants:
        ombre.addPolygon(facette(a1, p1, a2, p2))
    ombre.setFillRule(Qt.FillRule.WindingFill)
    _remplir(painter, QColor(40, 52, 48, 60), ombre.translated(3.0, 3.4))

    for a1, p1, a2, p2, lumiere in versants:

        roche = QColor("#A79C89" if lumiere > 0 else "#978D80")
        pied = QColor("#93A272")
        eclat = round(100 + 30 * lumiere)
        fondu = QRadialGradient(0, 0, 1)
        fondu.setColorAt(0.0, roche.lighter(eclat))
        fondu.setColorAt(0.62, roche.lighter(eclat))
        fondu.setColorAt(1.0, pied.lighter(eclat))
        pinceau = QBrush(fondu)
        pinceau.setTransform(QTransform(rx * 1.05, 0, 0, ry * 1.05, x, y))
        _remplir(painter, pinceau, facette(a1, p1, a2, p2))

        if neige > 0:
            blanc = QColor("#FFFFFF") if lumiere > -0.1 else QColor("#B4C8DB")
            if -0.1 < lumiere < 0.35:
                blanc = QColor("#E6EEF4")
            r1 = p1 * neige * alea.uniform(0.86, 1.14)
            r2 = p2 * neige * alea.uniform(0.86, 1.14)
            _remplir(painter, blanc, facette(a1, r1, a2, r2))


def _dessiner_montagnes(painter: QPainter, alea: random.Random) -> None:
    """Massif enneigé, avec ses contreforts, un lac, un refuge et un téléphérique."""

    # Alpages, qui se fondent dans la prairie aux deux bouts.
    for x in range(1222, 1580, 17):
        bord = min(1.0, (x - 1205) / 60, (1590 - x) / 60)
        couleur = QColor("#93A972")
        couleur.setAlpha(round(200 * bord))
        _remplir(painter, couleur, _tache(alea, x, 21, 24, 22, 0.16))

    # Contreforts d'abord, puis les sommets, du plus bas au plus haut.
    for x, y, rx, ry, neige in (
        (1236, 25, 20, 15, 0.0),
        (1258, 6, 22, 14, 0.0),
        (1284, 38, 22, 13, 0.0),
        (1352, 40, 24, 12, 0.22),
        (1362, 2, 24, 12, 0.30),
        (1452, 3, 26, 12, 0.30),
        (1486, 38, 26, 13, 0.24),
        (1532, 8, 24, 13, 0.0),
        (1546, 31, 21, 13, 0.0),
        (1268, 22, 24, 16, 0.38),
        (1516, 21, 26, 17, 0.42),
        (1426, 14, 25, 15, 0.52),
        (1302, 16, 30, 20, 0.62),
        (1336, 23, 27, 18, 0.58),
        (1474, 19, 32, 20, 0.66),
        (1380, 11, 30, 18, 0.64),
    ):
        _dessiner_sommet(painter, alea, x, y, rx, ry, neige)

    # Lac d'altitude, refuge et sentier.
    _remplir(painter, "#A9A586", _tache(alea, 1406, 33, 18, 7.2, 0.14))
    _remplir(painter, "#35A9B4", _tache(alea, 1406, 33, 15.6, 5.8, 0.14))
    _remplir(painter, "#6FD0CE", _tache(alea, 1403, 32, 9, 2.9, 0.1))
    _tracer(
        painter,
        "#F7EDD6",
        0.7,
        _courbe([(1424, 34), (1433, 38), (1444, 35), (1452, 40), (1460, 44)]),
        (2.4, 1.6),
    )
    _maison(painter, 1427, 31.6, 6.4, 4.6, -12, "#B4553C")

    # Téléphérique entre la vallée et un épaulement du grand sommet.
    _tracer(painter, QColor(40, 48, 56, 200), 0.45, [(1319, 41), (1311, 24)])
    _maison(painter, 1311, 23, 4.4, 3.4, 0, "#5D6B78")
    _disque(painter, OMBRE, 1318.6, 35.6, 1.5, 1.2)
    _remplir(painter, "#D9483B", QRectF(1314.4, 31.4, 3.0, 2.6))

    # Entrées du tunnel routier.
    for x, sens in ((1221, 1), (1553, -1)):
        y = y_route(x)
        _remplir(painter, "#CFC5B1", QRectF(x - 1.6, y - 3.8, 3.2, 7.6))
        _remplir(
            painter, "#39423F", QRectF(x + (0.2 if sens > 0 else -1.6), y - 2, 1.4, 4)
        )

    # Sapins au pied des pentes.
    for _ in range(150):
        x = alea.uniform(1210, 1580)
        y = alea.choice((alea.uniform(-1, 4), alea.uniform(37.5, HAUTEUR + 1)))
        pres_route = abs(y - y_route(x)) < 4.4 and (x < 1226 or x > 1548)
        if not pres_route and abs(x - 1445) > 24 and abs(x - 1316) > 8:
            _arbre(painter, x, y, alea.uniform(1.1, 2.0), "#4B7A55")


# 5 -- Ville, port et mer ------------------------------------------------------


def _immeuble(
    painter: QPainter, zone: QRectF, couleur: str, etages: float, alea: random.Random
) -> None:
    """Immeuble à toit plat : plus il est haut, plus son ombre est longue."""

    x1, y1, x2, y2 = zone.left(), zone.top(), zone.right(), zone.bottom()
    d = etages
    _remplir(
        painter,
        OMBRE,
        _polygone(
            [(x1, y2), (x1 + d, y2 + d), (x2 + d, y2 + d), (x2 + d, y1 + d), (x2, y1)]
        ),
    )
    teinte = QColor(couleur)
    _remplir(painter, teinte.darker(112), zone)
    _remplir(painter, teinte.lighter(107), zone.adjusted(0.5, 0.5, -0.5, -0.5))
    if zone.width() > 5:
        x, y = alea.uniform(x1 + 1.2, x2 - 3.4), alea.uniform(y1 + 1.0, y2 - 2.4)
        _remplir(painter, teinte.darker(130), QRectF(x, y, 2.0, 1.3))


def _dessiner_ville(painter: QPainter, alea: random.Random) -> None:
    """Quartiers, stade, place en étoile, tours et parc."""

    gauche, droite = 1628.0, 1902.0
    y_avenue = 26.0
    place = (1762.0, y_avenue)

    _remplir(painter, "#CFCBC0", QRectF(gauche, -1, droite - gauche, HAUTEUR + 2))

    # Rues perpendiculaires et rue haute.
    rues = [1652, 1686, 1722, 1802, 1836, 1870]
    for x in rues:
        _tracer(painter, "#EDE9DF", 2.4, [(x, -2), (x, 44)])
    _tracer(painter, "#EDE9DF", 2.4, [(gauche, 10.6), (droite, 10.6)])

    ilots = []
    limites = [gauche, *rues, droite]
    for x1, x2 in zip(limites, limites[1:]):
        for y1, y2 in ((-3, 8.8), (12.4, y_avenue - 4.2), (y_avenue + 4.2, 44)):
            ilots.append(QRectF(x1 + 2, y1, x2 - x1 - 4, y2 - y1))

    toits = ("#D9A184", "#C98E72", "#E2C9A6", "#B9C0C6", "#D8D2C6", "#CFAE8E")
    for ilot in ilots:

        centre = ilot.center()
        stade = 1686 < centre.x() < 1722 and centre.y() > 26
        parc = 1836 < centre.x() < 1870 and centre.y() > 26
        etoile = abs(centre.x() - place[0]) < 30 and centre.y() > 9
        if stade or parc or etoile:
            continue

        # Immeubles alignés sur les rues, autour d'une cour plantée.
        _remplir(painter, "#A9C08A", ilot)
        n = max(2, round(ilot.width() / 9))
        l = ilot.width() / n
        rangs = 2 if ilot.height() > 10.5 else 1
        h = ilot.height() / rangs
        affaires = 1802 < centre.x() < 1836
        for rang in range(rangs):
            for k in range(n):
                zone = QRectF(ilot.left() + k * l, ilot.top() + rang * h, l, h)
                if affaires:
                    if (k + rang) % 2 == 0:
                        _immeuble(
                            painter,
                            zone.adjusted(0.8, 0.6, -0.8, -0.6),
                            alea.choice(("#8FB3C4", "#A9C6D2", "#7E9FB2")),
                            4.6,
                            alea,
                        )
                    else:
                        _arbre(painter, zone.center().x(), zone.center().y(), 1.7)
                elif alea.random() < 0.1:
                    _arbre(painter, zone.center().x(), zone.center().y(), 2.0)
                else:
                    _immeuble(
                        painter,
                        zone.adjusted(0.25, 0.25, -0.25, -alea.uniform(0.3, 1.4)),
                        alea.choice(toits),
                        alea.uniform(1.1, 2.0),
                        alea,
                    )

    # Stade : tribunes ovales et pelouse tondue en bandes.
    painter.setPen(Qt.PenStyle.NoPen)
    for couleur, marge, rayon in (
        (OMBRE, -1.4, 6.0),
        ("#F4F1E8", 0.0, 6.0),
        ("#C65A4B", 1.0, 5.0),
        ("#EFE9DA", 2.2, 3.6),
    ):
        zone = QRectF(1688.5, 30.0, 31.0, 15.0).adjusted(marge, marge, -marge, -marge)
        if marge < 0:
            zone = zone.translated(1.6, 1.6)
        painter.setBrush(QColor(couleur))
        painter.drawRoundedRect(zone, rayon, rayon)
    for k in range(8):
        couleur = ("#63A657", "#74B565")[k % 2]
        _remplir(painter, couleur, QRectF(1693 + 2.75 * k, 33.6, 2.75, 7.8))
    painter.setPen(QPen(QColor(255, 255, 255, 220), 0.4))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawRect(QRectF(1693.8, 34.2, 20.4, 6.6))
    painter.drawLine(QLineF(1704, 34.2, 1704, 40.8))
    painter.drawEllipse(QPointF(1704, 37.5), 1.5, 1.5)

    # Parc et son bassin.
    _remplir(painter, "#8FBF6E", QRectF(1838, 30.2, 30, 14))
    _tracer(painter, "#EADFC4", 1.1, _courbe([(1838, 33), (1850, 36), (1868, 32)]))
    _remplir(painter, "#74BFD0", _tache(alea, 1853, 40, 7, 3.0, 0.12))
    for x, y in ((1841, 38), (1845, 32), (1856, 32.6), (1864, 37), (1862, 41)):
        _arbre(painter, x, y, 2.1)

    # Avenue, puis place en étoile avec ses rues rayonnantes et son arc.
    _tracer(painter, "#BDB8AC", 7.0, [(gauche - 14, y_avenue), (droite, y_avenue)])
    _tracer(painter, "#F1EDE3", 5.4, [(gauche - 14, y_avenue), (droite, y_avenue)])
    _remplir(painter, "#D3D8B4", QRectF(1724, 12.4, 76, 31))
    for k in range(12):
        angle = 2 * math.pi * k / 12
        bout = (place[0] + 40 * math.cos(angle), place[1] + 30 * math.sin(angle))
        _tracer(painter, "#F1EDE3", 5.4 if k % 6 == 0 else 2.6, [place, bout])
    for k in range(12):
        # Immeubles haussmanniens entre les rues.
        angle = 2 * math.pi * (k + 0.5) / 12
        painter.save()
        painter.translate(*place)
        painter.rotate(math.degrees(angle))
        for r in (12.6, 19.4, 26.4, 33.4):
            y = place[1] + r * math.sin(angle)
            demi = r * math.tan(math.pi / 12) - 1.5
            if 13.4 < y < 46 and abs(r * math.cos(angle)) < 37 and demi > 1.2:
                contour = _polygone(
                    [(r - 2.7, -demi + 0.7), (r + 2.7, -demi - 0.7)]
                    + [(r + 2.7, demi + 0.7), (r - 2.7, demi - 0.7)]
                )
                _remplir(painter, OMBRE, contour.translated(0.9, 0.7))
                _remplir(
                    painter, alea.choice(("#D8CDB6", "#CDBFA5", "#C4CBD0")), contour
                )
        painter.restore()
    _disque(painter, "#F1EDE3", *place, 8.6)
    _disque(painter, "#C9C3B4", *place, 4.8)
    _remplir(painter, OMBRE, QRectF(place[0] - 1.2, place[1] - 1.2, 5.6, 5.2))
    _remplir(painter, "#F7EFDD", QRectF(place[0] - 2.4, place[1] - 2.6, 4.8, 5.2))
    _remplir(painter, "#D6C6A4", QRectF(place[0] - 1.5, place[1] - 1.7, 3.0, 3.4))

    # Arbres d'alignement et circulation.
    for x in range(1632, 1900, 7):
        if abs(x - place[0]) > 11 and all(abs(x - rue) > 3 for rue in rues):
            for y in (y_avenue - 3.5, y_avenue + 3.5):
                _arbre(painter, x, y, 1.15)
    couleurs = ("#D9483B", "#F4F4F0", "#2F6F9F", "#F0B73F", "#3B444C", "#F4F4F0")
    for i in range(24):
        x = 1622 + 11.4 * i + alea.uniform(-2, 2)
        if abs(x - place[0]) > 10:
            y = y_avenue + (-1.25 if i % 2 else 1.25)
            _voiture(painter, x, y, couleurs[i % 6])
    for k in range(5):
        angle = 2 * math.pi * k / 5 + 0.4
        x, y = place[0] + 6.7 * math.cos(angle), place[1] + 6.7 * math.sin(angle)
        _voiture(painter, x, y, couleurs[k], math.degrees(angle) + 90)


def _dessiner_mer(painter: QPainter, alea: random.Random) -> None:
    """Mer, de la côte du port à la plage."""

    ouest = [(1934, -4), (1938, 8), (1930, 18), (1940, 28), (1934, 36), (1944, 46)]
    est = [(2520, -4), (2508, 6), (2524, 16), (2512, 27), (2526, 36), (2516, 46)]

    def etendue(retrait: float) -> QPainterPath:
        """Surface comprise entre les deux côtes, plus ou moins au large."""
        rive = _courbe([(x + retrait, y) for x, y in ouest])
        rive.connectPath(_courbe([(x - retrait, y) for x, y in reversed(est)]))
        rive.closeSubpath()
        return rive

    _remplir(painter, "#E3CF9D", etendue(-11))
    _remplir(painter, SABLE, etendue(-8))
    _remplir(painter, "#D8E9E0", etendue(-1.2))
    for retrait, couleur in (
        (0, "#9FDCD6"),
        (6, "#7FCDD0"),
        (14, "#63B9C7"),
        (26, "#4DA5BC"),
        (44, "#3F93B0"),
        (80, "#3787A7"),
    ):
        _remplir(painter, couleur, etendue(retrait))

    # Rides de lumière à la surface.
    painter.setPen(QPen(QColor(255, 255, 255, 62), 0.6))
    painter.drawLines(
        [
            QLineF(x, y, x + alea.uniform(3, 8), y + alea.uniform(-0.3, 0.3))
            for x, y in (
                (alea.uniform(1965, 2490), alea.uniform(1, 41)) for _ in range(150)
            )
        ]
    )


def _dessiner_port(painter: QPainter, alea: random.Random) -> None:
    """Quai à conteneurs, grue, jetée, phare et port de plaisance."""

    # Terre-plein et bassin.
    _remplir(painter, "#C6C2B7", QRectF(1900, -2, 48, 22))
    _remplir(painter, "#A8A498", QRectF(1946, -2, 2.4, 22))
    for ligne in range(3):
        for k in range(5):
            couleur = alea.choice(
                ("#D3553F", "#2F7E92", "#E6A93A", "#5E8F63", "#E9E4D8")
            )
            zone = QRectF(1905 + 6.6 * k, 0.6 + 4.6 * ligne, 5.8, 2.6)
            _remplir(painter, OMBRE, zone.translated(0.9, 1.0))
            _remplir(painter, couleur, zone)
            _remplir(
                painter, QColor(couleur).lighter(118), zone.adjusted(0, 0, 0, -1.3)
            )

    # Porte-conteneurs à quai, puis portique qui l'enjambe.
    painter.save()
    painter.translate(1955, 9)
    painter.rotate(90)
    _coque(painter, 0, 0, 27, 8.4, "#A83F35")
    _remplir(painter, "#E7DECB", QRectF(-12.4, -3.4, 22, 6.8))
    for k in range(5):
        for m in range(3):
            couleur = alea.choice(("#D3553F", "#2F7E92", "#E6A93A", "#5E8F63"))
            _remplir(painter, couleur, QRectF(-6.8 + 3.3 * k, -3.0 + 2.1 * m, 2.9, 1.8))
    _remplir(painter, "#FBF8EF", QRectF(-12.0, -3.2, 3.4, 6.4))
    painter.restore()
    _remplir(painter, OMBRE, QRectF(1938, 8.6, 25, 2.2))
    _remplir(painter, "#E8B43B", QRectF(1936, 6.4, 25, 0.9))
    _remplir(painter, "#E8B43B", QRectF(1936, 8.8, 25, 0.9))
    _remplir(painter, "#3E474F", QRectF(1951, 6.0, 3.0, 4.0))

    # Jetée de pierre et phare rayé, vu d'en haut.
    jetee = _courbe([(1938, 25), (1962, 24), (1986, 27), (2002, 33)])
    _tracer(painter, QColor(20, 60, 80, 80), 4.2, jetee.translated(1, 1.6))
    _tracer(painter, "#B8AE9C", 4.0, jetee)
    _tracer(painter, "#DDD5C5", 2.2, jetee)
    _remplir(
        painter, OMBRE, _polygone([(2000, 35), (2011, 44), (2013, 42), (2004, 31)])
    )
    for couleur, r in (
        ("#D7CDBB", 4.0),
        ("#D2493C", 3.0),
        ("#FFFFFF", 2.1),
        ("#D2493C", 1.2),
    ):
        _disque(painter, couleur, 2002, 33, r)
    _disque(painter, "#FFE28A", 2002, 33, 0.7)

    # Voiliers amarrés aux pontons.
    for y in (32.5, 39.5):
        _remplir(painter, "#C79C6B", QRectF(1942, y - 0.5, 27, 1.0))
        for k in range(6):
            for sens in (-1, 1):
                if (k + sens) % 5:
                    painter.save()
                    painter.translate(1946 + 4.2 * k, y + sens * 2.4)
                    painter.rotate(90 * sens)
                    couleur = alea.choice(("#FBF7EC", "#DCEAF0", "#F2D6C6"))
                    _coque(painter, 0, 0, 3.8, 1.7, couleur)
                    painter.restore()


def _palmier(painter: QPainter, x: float, y: float, r: float) -> None:
    for decalage, couleur in ((0.9, OMBRE), (0.0, QColor("#3F8A56"))):
        stylo = QPen(couleur, r * 0.42)
        stylo.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(stylo)
        painter.drawLines(
            [
                QLineF(
                    x + decalage,
                    y + decalage,
                    x + decalage + r * math.cos(k * math.pi / 3.5),
                    y + decalage + r * math.sin(k * math.pi / 3.5),
                )
                for k in range(7)
            ]
        )
    _disque(painter, "#7DBB62", x, y, r * 0.3)


def _dessiner_large(painter: QPainter, alea: random.Random) -> None:
    """Îles, bateaux et baleine."""

    # Atoll : lagon turquoise, plage, palmiers, cases et leur ponton.
    for forme, couleur in (
        (_tache(alea, 2136, 17, 47, 17, 0.08), "#4FB0C2"),
        (_tache(alea, 2136, 17, 41, 14, 0.08), "#7AD3CF"),
        (_tache(alea, 2136, 17, 34, 11, 0.08), "#A6E5D8"),
        (_tache(alea, 2130, 16, 24, 8.4, 0.12), "#F6E6BC"),
        (_tache(alea, 2127, 15.4, 18, 6.0, 0.14), "#86BD70"),
    ):
        _remplir(painter, couleur, forme)
    for x, y in (
        (2114, 14),
        (2119, 18),
        (2124, 12.6),
        (2130, 17.6),
        (2136, 13),
        (2141, 17),
    ):
        _palmier(painter, x, y, alea.uniform(2.4, 3.1))
    _remplir(
        painter, "#B48A5C", _courbe([(2146, 20), (2158, 24), (2170, 25)], ferme=True)
    )
    _tracer(painter, "#B48A5C", 1.1, [(2148, 20.4), (2174, 25.4)])
    for x, y in ((2160, 20.6), (2168, 22.0), (2163, 27.2), (2172, 28.8)):
        _tracer(painter, "#B48A5C", 0.7, [(x, y), (x + 0.6, 23.4)])
        _disque(painter, QColor(20, 80, 96, 80), x + 0.9, y + 1.0, 2.2)
        _disque(painter, "#C99A5E", x, y, 2.2)
        _disque(painter, "#E3BD83", x - 0.5, y - 0.6, 1.1)

    # Île volcanique et son cratère.
    _remplir(painter, "#5BB5C4", _tache(alea, 2322, 27, 37, 14, 0.10))
    _remplir(painter, "#D9C79A", _tache(alea, 2322, 27, 31, 11.4, 0.12))
    _remplir(painter, "#7BAC67", _tache(alea, 2322, 26.6, 28, 9.8, 0.14))
    for k in range(22):
        angle = 2 * math.pi * k / 22
        suivant = 2 * math.pi * (k + 1) / 22
        jour = math.cos(angle + math.pi / 4 + 0.15) * -1
        teinte = QColor("#8F8672").lighter(round(100 + 22 * jour))
        _remplir(
            painter,
            teinte,
            _polygone(
                [(2318, 26)]
                + [
                    (2318 + 17 * r * math.cos(a), 26 + 7.4 * r * math.sin(a))
                    for a, r in ((angle, 1.0 if k % 2 else 0.78), (suivant, 0.9))
                ]
            ),
        )
    _disque(painter, "#6E6455", 2318, 25.6, 4.6, 2.6)
    _disque(painter, "#3E3A38", 2318, 25.8, 3.5, 1.9)
    _disque(painter, "#F0713A", 2318, 26.0, 1.9, 0.9)
    for x, y in ((2340, 30), (2345, 26), (2336, 34), (2298, 31), (2302, 21.4)):
        _arbre(painter, x, y, 1.9, "#4F8A53")

    # Bateaux : régate, chalutier et ferry.
    _voilier(painter, 2044, 11, 9.0, "#FFFFFF")
    _voilier(painter, 2064, 20, 9.0, "#F3B95A")
    _voilier(painter, 2050, 32, 9.0, "#E97A66")

    _sillage(painter, 2216, 34, 34, 4.0)
    _coque(painter, 2230, 34, 32, 7.6, "#F7F4EA")
    _remplir(painter, "#D9E2E6", QRectF(2218, 31.6, 20, 4.8))
    _remplir(painter, "#2F7E92", QRectF(2219, 32.6, 16, 2.8))
    _remplir(painter, "#D3553F", QRectF(2222, 33.0, 3.4, 2.0))
    for x in (2229, 2232.4):
        _remplir(painter, "#F3EBD8", QRectF(x, 32.3, 2.0, 3.4))

    # Baleine qui souffle et dauphins.
    baleine = QPainterPath(QPointF(2272, 10))
    baleine.cubicTo(2272, 5.4, 2263, 4.6, 2256, 6.2)
    baleine.cubicTo(2249, 7.8, 2245, 9.2, 2241, 9.4)
    baleine.cubicTo(2239.6, 7.4, 2237.4, 5.6, 2233.6, 5.0)
    baleine.cubicTo(2234.4, 7.4, 2235, 9, 2236.4, 10)
    baleine.cubicTo(2235, 11, 2234.4, 12.6, 2233.6, 15.0)
    baleine.cubicTo(2237.4, 14.4, 2239.6, 12.6, 2241, 10.6)
    baleine.cubicTo(2245, 10.8, 2249, 12.2, 2256, 13.8)
    baleine.cubicTo(2263, 15.4, 2272, 14.6, 2272, 10)
    _remplir(painter, QColor(210, 240, 244, 80), _tache(alea, 2254, 10, 23, 7.4, 0.1))
    for y in (6.0, 14.0):
        _disque(painter, "#24536D", 2261, y, 2.6, 1.5)
    _remplir(painter, "#2F6480", baleine)
    _tracer(painter, QColor(170, 208, 220, 130), 0.8, [(2246, 9.6), (2261, 7.6)])
    _disque(painter, QColor(255, 255, 255, 130), 2266.4, 9.6, 3.2)
    _disque(painter, QColor(255, 255, 255, 235), 2266, 10, 1.4)
    for x, y in ((2388, 12), (2396, 16), (2404, 11)):
        _tracer(
            painter, QColor(255, 255, 255, 150), 0.7, [(x - 6, y + 0.4), (x - 2, y)]
        )
        _tracer(
            painter,
            "#35647C",
            1.5,
            _courbe([(x - 2.6, y + 0.6), (x, y - 0.7), (x + 2.6, y)]),
        )

    _voilier(painter, 2430, 31, 11.0, "#FFFFFF")
    _voilier(painter, 2466, 9, 8.0, "#7FC4B6")


def _dessiner_plage(painter: QPainter, alea: random.Random) -> None:
    """Plage, ponton, parasols et dunes."""

    # Le sable s'élargit derrière la rive et se termine en dunes.
    sable = _courbe(
        [(2524, -6), (2562, -4), (2556, 9), (2568, 20), (2558, 31), (2566, 46)]
        + [(2524, 46), (2532, 36), (2520, 27), (2530, 16), (2516, 6)],
        ferme=True,
    )
    _remplir(painter, SABLE, sable)

    places = [(2536, 5), (2544, 11), (2538, 17), (2548, 23), (2537, 27), (2545, 34)]
    places += [(2551, 5), (2553, 15), (2538, 39), (2553, 39)]
    _baigneurs(painter, alea, places)

    _remplir(painter, OMBRE, QRectF(2489, 22.6, 38, 2.0))
    _remplir(painter, "#B98F62", QRectF(2488, 20.8, 39, 2.2))
    _remplir(painter, "#B98F62", QRectF(2484, 18.8, 6, 6.2))
    _maison(painter, 2487, 21.9, 4.6, 4.0, 0, "#D96A55")

    for _ in range(26):
        x, y = alea.uniform(2563, 2592), alea.uniform(0, HAUTEUR)
        if abs(y - y_route(x)) > 4.4:
            _arbre(
                painter,
                x,
                y,
                alea.uniform(1.2, 2.3),
                alea.choice(("#6F9B5A", "#8BA765")),
            )
    for x, y, couleur in (
        (2602, 9, "#5C8FA3"),
        (2614, 13, "#D98760"),
        (2628, 8, "#5C8FA3"),
    ):
        _maison(painter, x, y, 8.4, 5.4, alea.uniform(-10, 10), couleur)
    for x, y in ((2608, 4), (2621, 6), (2634, 15), (2624, 37), (2612, 38)):
        _arbre(painter, x, y, alea.uniform(1.8, 2.6))


# 6 -- Paysage complet ---------------------------------------------------------


def _dessiner_route(painter: QPainter, alea: random.Random) -> None:
    """Route principale, interrompue par le tunnel, la ville et la mer."""

    for x1, x2 in ((-10, 1222), (1552, 1640), (2572, LONGUEUR + 10)):
        trace = _segment_route(x1, x2)
        _tracer(painter, BORD_ROUTE, 4.6, trace)
        _tracer(painter, ROUTE, 3.6, trace)
        _tracer(painter, QColor(255, 255, 255, 190), 0.45, trace, (5, 5))

    for i, x in enumerate(
        (44, 118, 214, 310, 392, 498, 640, 726, 848, 990, 1172, 1590)
    ):
        pente = math.degrees(math.atan2(y_route(x + 2) - y_route(x - 2), 4))
        _voiture(
            painter, x, y_route(x) + alea.choice((-0.9, 0.9)), VOITURES[i % 5], pente
        )


def dessiner_vue_du_ciel(painter: QPainter) -> None:
    """
    Dessine la bande complète, de `LONGUEUR` sur `HAUTEUR` : campagne, rivière,
    village, château, forêt, montagnes, ville, port, îles et plage.
    """

    alea = random.Random(12)

    painter.save()
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

    _dessiner_prairies(painter, alea)
    _dessiner_mer(painter, alea)
    _dessiner_campagne(painter, alea)
    _dessiner_riviere(painter)
    _dessiner_route(painter, alea)
    _dessiner_pont(painter)
    _dessiner_village(painter, alea)
    _dessiner_chateau(painter, alea)
    _dessiner_foret(painter, alea)
    _dessiner_montagnes(painter, alea)
    _dessiner_ville(painter, alea)
    _dessiner_port(painter, alea)
    _dessiner_large(painter, alea)
    _dessiner_plage(painter, alea)

    painter.restore()


# 7 -- Aéroports ---------------------------------------------------------------


BETON = "#C9C8C0"
JAUNE_PISTE = "#E3B73C"
HAUT_PISTE, BAS_PISTE = Y_PISTE - 11.0, Y_PISTE + 11.0


def _dessiner_pelouse(painter: QPainter, longueur: float) -> None:
    """Prairie d'un aéroport, tondue en bandes."""

    _remplir(painter, HERBE, QRectF(0, 0, longueur, HAUTEUR))
    for k in range(0, 40, 2):
        _remplir(painter, QColor(255, 255, 255, 22), QRectF(10 * k, 0, 10, HAUTEUR))


def _dessiner_piste(
    painter: QPainter, alea: random.Random, debut: float, fin: float
) -> None:
    """Piste d'atterrissage, de son seuil à son extrémité."""

    longueur = fin - debut

    # Accotements, asphalte et traces de pneus.
    _remplir(
        painter, "#8E979B", QRectF(debut - 4, HAUT_PISTE - 1.2, longueur + 20, 24.4)
    )
    _remplir(painter, "#566069", QRectF(debut - 4, HAUT_PISTE, longueur + 4, 22.0))
    for _ in range(26):
        x, l = debut + alea.uniform(20, 200), alea.uniform(20, 60)
        y = Y_PISTE + alea.choice((-1, 1)) * alea.uniform(1.4, 4.0)
        _remplir(painter, QColor(30, 36, 42, 34), QRectF(x, y, l, 0.8))

    # Marquages : bords, seuil, axe et zone de toucher.
    blanc = QColor(250, 249, 242, 235)
    for y in (HAUT_PISTE + 1.0, BAS_PISTE - 1.6):
        _remplir(painter, blanc, QRectF(debut - 4, y, longueur + 4, 0.6))
    for k in range(4):
        for sens in (-1, 1):
            y = Y_PISTE + sens * (2.2 + 2.1 * k)
            _remplir(painter, blanc, QRectF(debut + 5, y - 0.6, 12, 1.2))
            if k in (1, 2):
                _remplir(painter, blanc, QRectF(debut + 108, y - 0.7, 14, 1.4))
    for x in range(26, int(longueur) - 12, 16):
        _remplir(painter, blanc, QRectF(debut + x, Y_PISTE - 0.45, 9, 0.9))

    # Balisage lumineux.
    for x in range(4, int(longueur), 14):
        for y in (HAUT_PISTE - 0.6, BAS_PISTE + 0.6):
            _disque(painter, QColor(255, 226, 140, 90), debut + x, y, 1.2)
            _disque(painter, "#FFF6D2", debut + x, y, 0.5)


def _dessiner_avion_au_contact(painter: QPainter, x: float, bande: str) -> None:
    """Avion garé au-dessus de la vue : seuls son nez et sa passerelle y entrent."""

    nez = QPainterPath(QPointF(x - 1.9, -2))
    nez.cubicTo(x - 1.9, 2.0, x - 1.1, 3.0, x, 3.1)
    nez.cubicTo(x + 1.1, 3.0, x + 1.9, 2.0, x + 1.9, -2)
    nez.closeSubpath()
    _remplir(painter, OMBRE, nez.translated(1.3, 0.9))
    _remplir(painter, "#FBFBF8", nez)
    _remplir(painter, "#33495A", QRectF(x - 1.1, 1.3, 2.2, 0.7))
    _remplir(painter, bande, QRectF(x - 1.9, -1, 3.8, 0.9))
    _remplir(painter, "#8D979D", QRectF(x - 13, -0.7, 11.2, 1.7))


def _dessiner_chariots(painter: QPainter, x: float, y: float) -> None:
    """Tracteur et ses chariots à bagages."""

    for k, couleur in enumerate(("#3B444C", "#D3553F", "#2F7E92", "#E6A93A")):
        _remplir(painter, OMBRE, QRectF(x + 0.4 + 3.4 * k, y + 0.5, 2.8, 1.6))
        _remplir(painter, couleur, QRectF(x + 3.4 * k, y, 2.8, 1.5))


def dessiner_aeroport_depart(painter: QPainter) -> None:
    """
    Dessine l'aéroport de départ, de `LONGUEUR_DEPART` sur `HAUTEUR` : la piste
    est centrée et le bord droit se raccorde au début du paysage.
    """

    alea = random.Random(5)
    fin = 372.0

    painter.save()
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

    _dessiner_pelouse(painter, LONGUEUR_DEPART)
    for _ in range(12):
        x, y = alea.uniform(398, 416), alea.uniform(4, 38)
        _remplir(painter, QColor(141, 179, 110, 90), _tache(alea, x, y, 12, 5))

    # Tarmac, voies de circulation et leur ligne jaune.
    _remplir(painter, BETON, QRectF(-2, -2, 268, 7.4))
    for x in (34, 238):
        voie = _courbe([(x - 8, 2), (x, 6), (x + 7, 12), (x + 15, 16)])
        _tracer(painter, BETON, 8.0, voie)
        _tracer(painter, JAUNE_PISTE, 0.6, voie)
    _tracer(painter, JAUNE_PISTE, 0.6, [(-2, 3.8), (266, 3.8)])

    # Avions au contact, chariots à bagages et camion-citerne.
    for x, bande in ((78, "#D3553F"), (126, "#2F7E92"), (174, "#E0A02F")):
        _dessiner_avion_au_contact(painter, x, bande)
    _dessiner_chariots(painter, 100, 0.9)
    _voiture(painter, 206, 1.6, "#F4F4F0")
    _remplir(painter, "#D9DEE0", QRectF(199.6, 0.8, 4.8, 1.6))

    # Piste, puis chevrons du prolongement d'arrêt et feux rouges d'extrémité.
    _dessiner_piste(painter, alea, 0.0, fin)
    for k in range(3):
        x = fin + 2.5 + 4.4 * k
        chevron = [(x, HAUT_PISTE + 2), (x + 3.6, Y_PISTE), (x, BAS_PISTE - 2)]
        _tracer(painter, JAUNE_PISTE, 0.9, chevron)
    for k in range(6):
        _disque(painter, "#E8503F", fin, HAUT_PISTE + 2 + 3.6 * k, 0.6)

    # Tour de contrôle, caserne, parc de stationnement et route d'accès.
    acces = [(LONGUEUR_DEPART + 9, y_route(9)), (LONGUEUR_DEPART, y_route(0))]
    acces += [(LONGUEUR_DEPART - 9, y_route(-9)), (408, 33), (392, 38.6), (372, 38.4)]
    acces = _courbe([*acces, (300, 38.4), (46, 38.4)])
    _tracer(painter, BORD_ROUTE, 4.6, acces)
    _tracer(painter, ROUTE, 3.6, acces)
    _tracer(painter, QColor(255, 255, 255, 190), 0.45, acces, (5, 5))
    _remplir(painter, "#BDBAB0", QRectF(150, 35.4, 62, 7))
    for k in range(17):
        if k % 6 != 4:
            _voiture(painter, 153.6 + 3.5 * k, 38.4, VOITURES[(k * 3) % 5], 90)
    _voiture(painter, 262, 39.2, "#F0B73F")
    _voiture(painter, 336, 37.6, "#2F6F9F")

    _remplir(painter, OMBRE, _polygone([(44, 39), (58, 48), (64, 48), (50, 36)]))
    for couleur, r in (("#DAD6CB", 4.2), ("#3D5B6B", 3.3), ("#EFECE2", 2.4)):
        _disque(painter, couleur, 46, 37.6, r)
    _tracer(painter, "#D3553F", 0.6, [(46, 37.6), (47.6, 36.2)])
    _maison(painter, 116, 38, 15, 6.6, 0, "#C4523F")
    _voiture(painter, 129, 38.4, "#E33C2E")

    # Manche à air et bouquets d'arbres.
    _remplir(painter, OMBRE, QRectF(286.6, 5.0, 8.6, 1.5))
    for k in range(5):
        couleur = ("#EC6A3C", "#FFF9EE")[k % 2]
        _remplir(painter, couleur, QRectF(286 + 1.7 * k, 3.6 + 0.12 * k, 1.7, 1.7))
    _disque(painter, "#6B747A", 285.6, 4.4, 0.8)
    arbres = [(310, 3), (324, 6), (338, 2), (352, 5), (396, 6), (404, 14), (396, 25)]
    for x, y in arbres:
        _arbre(painter, x, y, alea.uniform(1.8, 2.7))

    painter.restore()


def _dessiner_aerogare(painter: QPainter) -> None:
    """Aérogare d'arrivée, dont le toit barre toute la hauteur de la vue."""

    g, d = X_AEROGARE, X_AEROGARE + 42.0
    _remplir(painter, OMBRE, QRectF(g + 6, -2, d - g, HAUTEUR + 4))

    # Façade vitrée côté pistes, toit en vagues et verrières.
    _remplir(painter, "#7FB3C2", QRectF(g, -2, 5, HAUTEUR + 4))
    for k in range(12):
        _remplir(painter, "#D7E8EC", QRectF(g, -0.4 + 3.9 * k, 5, 0.6))
    for k in range(6):
        x = g + 4 + 6.4 * k
        toit = QLinearGradient(x, 0, x + 6.4, 0)
        toit.setColorAt(0.0, QColor("#FBFAF5"))
        toit.setColorAt(0.6, QColor("#E6E6E0"))
        toit.setColorAt(1.0, QColor("#C3C8C7"))
        _remplir(painter, QBrush(toit), QRectF(x, -2, 6.4, HAUTEUR + 4))
    for y in (4.0, 14.5, 25.0, 35.5):
        _remplir(painter, "#A9B4B7", QRectF(g + 12.6, y - 0.4, 17.2, 4.4))
        _remplir(painter, "#8CC4D4", QRectF(g + 13.2, y, 16.0, 3.2))
        _remplir(painter, "#C4E3EA", QRectF(g + 13.2, y, 16.0, 1.2))
    _remplir(painter, "#1F6A78", QRectF(g + 5.4, -2, 1.8, HAUTEUR + 4))
    _remplir(painter, "#EE7A5E", QRectF(g + 7.2, -2, 0.8, HAUTEUR + 4))

    # Rotonde de chaque passerelle ; celle du bas dessert un autre poste.
    for y in (Y_ROTONDE, HAUTEUR - Y_ROTONDE + 1.0):
        _disque(painter, OMBRE, g - 0.2, y + 0.9, 2.9)
        _disque(painter, "#8D979D", g - 1.0, y, 2.8)
        _disque(painter, "#C5CCCF", g - 1.4, y - 0.4, 1.9)


def dessiner_aeroport_arrivee(painter: QPainter) -> None:
    """
    Dessine l'aéroport d'arrivée, de `LONGUEUR_ARRIVEE` sur `HAUTEUR`. La piste
    mène au tarmac, où l'avion s'arrête à l'abscisse `X_STATIONNEMENT`, face à
    l'aérogare. Le bord droit se raccorde au début du paysage.
    """

    alea = random.Random(9)
    seuil, fin = 92.0, 380.0

    painter.save()
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

    _dessiner_pelouse(painter, LONGUEUR_ARRIVEE)
    for _ in range(26):
        x, y = alea.uniform(552, 626), alea.uniform(2, 40)
        _remplir(painter, QColor(141, 179, 110, 90), _tache(alea, x, y, 13, 5))

    # Rampe d'approche : des barres de feux guident l'avion jusqu'au seuil.
    for k in range(6):
        x = 22 + 11 * k
        for ecart in (-3.6, -1.8, 0, 1.8, 3.6):
            _disque(painter, QColor(255, 240, 190, 110), x, Y_PISTE + ecart, 1.1)
            _disque(painter, "#FFFFFF", x, Y_PISTE + ecart, 0.5)

    # Piste, qui débouche sur un tarmac en dalles.
    _dessiner_piste(painter, alea, seuil, fin)
    _remplir(painter, "#8E979B", QRectF(fin - 1.2, -2, 4, HAUTEUR + 4))
    _remplir(painter, BETON, QRectF(fin, -2, X_AEROGARE - fin + 2, HAUTEUR + 4))
    painter.setPen(QPen(QColor(120, 122, 116, 70), 0.4))
    painter.drawLines(
        [QLineF(x, 0, x, HAUTEUR) for x in range(393, int(X_AEROGARE), 13)]
        + [QLineF(fin, y, X_AEROGARE, y) for y in (8.0, 34.0)]
    )
    for k in range(7):
        y = HAUT_PISTE + 1.8 + 3.1 * k
        _disque(painter, QColor(110, 230, 150, 110), seuil - 3.0, y, 1.1)
        _disque(painter, "#4CC27A", seuil - 3.0, y, 0.55)

    # Ligne de guidage, poste de stationnement et repère d'arrêt.
    _tracer(painter, JAUNE_PISTE, 0.8, [(fin + 1, Y_PISTE), (X_NEZ, Y_PISTE)])
    _tracer(painter, JAUNE_PISTE, 0.9, [(X_NEZ, Y_PISTE - 3), (X_NEZ, Y_PISTE + 3)])
    zone = [(X_NEZ - 38, 2.4), (X_NEZ + 3, 2.4), (X_NEZ + 3, 39.6), (X_NEZ - 38, 39.6)]
    _tracer(painter, "#D8645A", 0.5, [*zone, zone[0]], (4, 3))

    # Accueil au sol : placeur et ses bâtons, chariots, citerne et équipe.
    x = X_NEZ + 6.0
    for sens in (-1, 1):
        _tracer(
            painter, "#FF8A2B", 0.8, [(x, Y_PISTE), (x - 2.0, Y_PISTE + 2.6 * sens)]
        )
    _disque(painter, OMBRE, x + 0.6, Y_PISTE + 0.7, 1.1)
    _disque(painter, "#F0B21E", x, Y_PISTE, 1.1)
    _disque(painter, "#5A4133", x, Y_PISTE, 0.55)
    _dessiner_chariots(painter, 446, 39.8)
    _voiture(painter, 456, 1.2, "#F4F4F0")
    _remplir(painter, "#D9DEE0", QRectF(449.6, 0.4, 4.8, 1.6))
    for x, y in ((477, 38.6), (480.4, 39.6), (483, 38.4), (478, 3.0), (481.4, 2.2)):
        _disque(painter, OMBRE, x + 0.4, y + 0.5, 0.75)
        _disque(painter, alea.choice(("#F0B21E", "#EC6A3C")), x, y, 0.75)
        _disque(painter, "#5A4133", x, y, 0.38)

    # Camions de pompiers, de part et d'autre du passage.
    for y in Y_POMPIERS:
        _remplir(painter, OMBRE, QRectF(X_POMPIERS - 3.4, y - 0.7, 8.0, 2.6))
        _remplir(painter, "#D63A2C", QRectF(X_POMPIERS - 4.0, y - 1.2, 8.0, 2.4))
        _remplir(painter, "#FBF6EC", QRectF(X_POMPIERS - 4.0, y - 0.3, 5.4, 0.6))
        _remplir(painter, "#33495A", QRectF(X_POMPIERS + 2.2, y - 0.9, 1.0, 1.8))

    _dessiner_aerogare(painter)

    # Dépose des voyageurs, avec ses taxis et son car.
    x = X_AEROGARE + 52.0
    _tracer(painter, BORD_ROUTE, 6.6, [(x, -2), (x, HAUTEUR + 2)])
    _tracer(painter, ROUTE, 5.6, [(x, -2), (x, HAUTEUR + 2)])
    for y, couleur in (
        (4, "#F0B73F"),
        (8.4, "#F0B73F"),
        (12.8, "#F4F4F0"),
        (36, "#2F6F9F"),
    ):
        _voiture(painter, x - 1.4, y, couleur, 90)
    _remplir(painter, OMBRE, QRectF(x + 0.8, 15.6, 2.4, 8.4))
    _remplir(painter, "#EE7A5E", QRectF(x + 0.2, 15.0, 2.2, 8.0))
    _remplir(painter, "#FBF6EC", QRectF(x + 0.6, 16.4, 1.4, 5.2))

    # Route de sortie, qui rejoint celle du paysage par un rond-point fleuri.
    sortie = [(x + 2, 29.0), (x + 18, 29.4), (LONGUEUR_ARRIVEE - 20, 29.6)]
    sortie += [(LONGUEUR_ARRIVEE - 9, y_route(-9)), (LONGUEUR_ARRIVEE, y_route(0))]
    sortie = _courbe([*sortie, (LONGUEUR_ARRIVEE + 9, y_route(9))])
    rond = (x + 27.0, 29.4)
    for couleur, epaisseur, r in ((BORD_ROUTE, 4.6, 8.0), (ROUTE, 3.6, 7.5)):
        _tracer(painter, couleur, epaisseur, sortie)
        _disque(painter, couleur, *rond, r)
    _tracer(painter, QColor(255, 255, 255, 190), 0.45, sortie, (5, 5))
    _disque(painter, ROUTE, *rond, 7.0)
    _disque(painter, "#7FB061", *rond, 4.0)
    for k in range(8):
        angle = math.pi * k / 4
        fleur = (rond[0] + 2.6 * math.cos(angle), rond[1] + 2.6 * math.sin(angle))
        _disque(painter, ("#E4604E", "#F0B23E")[k % 2], *fleur, 0.8)
    _arbre(painter, *rond, 1.4)
    _voiture(painter, rond[0] + 1.0, rond[1] - 5.6, "#D9483B")
    _voiture(painter, LONGUEUR_ARRIVEE - 8, y_route(-8) + 0.9, "#F4F4F0", -4)

    # Parc de stationnement, ombragé d'arbres.
    _remplir(painter, "#BDBAB0", QRectF(x + 9, 2.4, 48, 14.6))
    for rang, y in enumerate((5.2, 14.0)):
        for k in range(13):
            if (k * 5 + rang * 3) % 7 != 2:
                couleur = VOITURES[(k * 2 + rang) % 5]
                _voiture(painter, x + 11.4 + 3.6 * k, y, couleur, 90)
    for k in range(6):
        _arbre(painter, x + 13 + 8 * k, 9.6, 1.3)
    for ecart, y in (
        (10, 38),
        (17, 41),
        (42, 39),
        (51, 36.6),
        (60, 40),
        (63, 20),
        (62, 6),
    ):
        _arbre(painter, x + ecart, y, alea.uniform(1.8, 2.7))

    painter.restore()


def dessiner_accueil(painter: QPainter, temps: float, passerelle: float) -> None:
    """
    Dessine ce qui passe au-dessus de l'avion à l'arrivée, dans le repère de
    `dessiner_aeroport_arrivee` : l'arche d'eau des pompiers, dont les jets
    ruissellent selon `temps`, et la passerelle, repliée (0) ou accolée (1).
    """

    # Les deux jets retombent ensemble au milieu du passage.
    for sens, y in zip((1, -1), Y_POMPIERS):
        for k, ecart in enumerate((-2.4, 0.0, 2.4)):
            jet = QPainterPath(QPointF(X_POMPIERS + 3.0, y))
            jet.quadTo(
                QPointF(X_POMPIERS + 3.0 + ecart * 1.8, y + 9 * sens),
                QPointF(X_POMPIERS + 3.0 + ecart * 2.4, Y_PISTE - (1.0 - k) * sens),
            )
            _tracer(painter, QColor(232, 246, 252, 95), 1.7, jet)
            gouttes = QPen(QColor(255, 255, 255, 215), 0.8, Qt.PenStyle.CustomDashLine)
            gouttes.setDashPattern([2.2, 3.0])
            gouttes.setDashOffset(-14.0 * temps + 1.7 * k)
            painter.setPen(gouttes)
            painter.drawPath(jet)
    for ecart, r in ((-5.0, 2.2), (0.0, 3.0), (5.0, 2.2)):
        _disque(
            painter, QColor(255, 255, 255, 70), X_POMPIERS + 3.0 + ecart, Y_PISTE, r
        )

    # Bras télescopique, de la rotonde à la porte avant.
    depart = QPointF(X_AEROGARE - 1.0, Y_ROTONDE)
    porte = QPointF(X_PORTE, Y_PISTE - 2.6)
    ligne = QLineF(depart, porte)
    longueur = 5.5 + (ligne.length() - 5.5) * max(0.0, min(1.0, passerelle))

    painter.save()
    painter.translate(depart)
    painter.rotate(-ligne.angle())
    _remplir(painter, OMBRE, QRectF(1.6, 1.0, longueur - 1.2, 2.6))
    _remplir(painter, "#9AA5AA", QRectF(1.6, -0.9, longueur - 2.0, 1.9))
    _remplir(painter, "#D3DADC", QRectF(1.6, -1.2, 4.6, 2.5))
    _remplir(painter, "#5C6970", QRectF(longueur - 2.0, -1.5, 2.2, 3.0))
    painter.restore()
