################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_1/                                          #
# Onglet 1.03 – Bouton de création des cartes                                  #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math

from functools import lru_cache

from PyQt6.QtCore import QElapsedTimer, QPointF, QRectF, Qt, QTimer
from PyQt6.QtGui import (
    QColor,
    QFont,
    QFontMetricsF,
    QImage,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPolygonF,
    QRadialGradient,
)
from PyQt6.QtWidgets import (
    QApplication,
    QLabel,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from _0_Utilitaires._0_2_fonctions_graphiques import ENCRE
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_dessin import (
    couleurs_onglet,
    dessiner_cachet,
    melanger,
)

# 1 -- Constantes --------------------------------------------------------------


# Billet : un talon pour la presse à gauche, un autre pour les cartes à droite.
HAUTEUR_BOUTON = 76
RAYON = 11.0
ENCOCHE = 5.0
LARGEUR_TALON = 126.0
MARGE_FEUILLES = 20.0  # de chaque côté du fil

# Établi de bois sous la presse : son dessus, puis son chant.
HAUTEUR_ETABLI = 10.0
BOIS = ("#E0B27A", "#C08D55")

# Presse, dans son propre repère ; ses pieds sont à y = HAUTEUR_PRESSE.
LARGEUR_PRESSE = 96.0
HAUTEUR_PRESSE = 58.0
COURSE_PLATINE = 7.0

# Feuilles qui sèchent sur le fil.
PAS_FEUILLES = 52.0

# Durée d'un tirage complet de la presse, en secondes.
DUREE_TIRAGE = 3.4

FONTE_SOMBRE = "#171D2B"
FONTE = "#2B3550"
FONTE_CLAIRE = "#5D6E94"
FONTE_REFLET = "#A9BBDD"

ACIER_SOMBRE = "#5C6B80"
ACIER = "#A3B1C4"
ACIER_CLAIR = "#F2F6FB"

LAITON_SOMBRE = "#8F5A22"
LAITON = "#DE9F48"
LAITON_CLAIR = "#FFE6B0"

PAPIER = "#FBFCFF"
PAPIER_OMBRE = "#C9D4E6"
MER = "#D6E8F6"
COTE = "#4C6288"
TERRES = ("#63BBA9", "#F7B07F", "#EE7D7A", "#7B9DE4", "#B497E6", "#A2D389")


# 2 -- Cartes imprimées --------------------------------------------------------


# Contours simplifiés des tables géographiques, sur 100 de haut : largeur, couleur
# de chaque zone puis zones, séparées par « ; ». « / » sépare les îles.
CONTOURS = {
    "France": (
        103,
        "1032441043525",
        """
        49,66 52,67 58,63 65,71 69,70 75,72 73,70 80,62 86,59 83,48 70,47 63,51
        60,45 56,44 50,48 53,53 ; 56,28 56,44 60,45 63,51 70,47 78,48 85,37 78,32
        75,35 62,32 59,28 ; 4,29 1,29 10,35 19,37 20,35 25,34 26,27 11,23 1,25 0,28
        3,27 ; 35,39 43,49 53,47 56,44 56,30 48,29 45,22 44,24 40,24 41,27 39,35
        37,35 ; 95,90 100,100 103,93 101,87 ; 60,30 75,35 78,32 85,37 93,22 73,16
        64,11 58,27 ; 46,19 56,20 59,23 64,8 51,0 45,2 ; 45,10 36,14 32,19 20,14
        23,27 34,27 40,30 40,25 44,24 47,19 ; 26,56 29,58 29,62 26,58 25,72 22,81
        32,85 34,80 32,74 41,72 44,63 49,63 52,59 52,50 50,48 43,49 35,41 28,42
        30,48 26,49 ; 32,85 39,85 49,91 56,88 56,83 64,79 68,71 65,71 58,63 50,67
        49,63 44,63 41,72 32,74 34,80 ; 19,43 30,49 28,42 34,41 37,35 39,35 40,30
        27,26 25,34 17,37 ; 64,79 76,83 82,82 89,72 84,71 81,62 79,62 73,70 75,72
        67,70 69,73 ; 45,21 48,29 52,30 59,27 57,20 47,20
        """,
    ),
    "Italie": (
        85,
        "041235",
        """
        29,17 30,12 28,12 27,5 19,6 17,12 11,8 1,12 0,19 3,27 10,31 15,25 25,29
        19,24 19,21 20,19 33,20 ; 20,19 18,24 20,26 24,25 30,29 34,27 36,28 36,31
        43,31 40,18 50,12 51,5 41,4 39,0 27,2 27,11 29,12 29,17 33,20 ; 29,28 24,25
        22,26 29,40 43,54 52,56 53,52 46,48 48,47 49,33 ; 47,44 46,48 53,53 53,60
        64,67 68,80 64,85 67,88 75,74 71,71 75,63 85,67 81,62 67,54 67,49 58,48
        52,40 ; 41,89 56,99 61,100 64,84 51,88 48,85 ; 20,55 11,63 13,65 13,78 21,76
        23,63
        """,
    ),
    "Australie": (
        111,
        "4210153",
        """
        96,77 101,81 111,53 107,55 77,55 77,71 91,77 ; 68,46 68,17 61,11 65,5 64,3
        48,4 44,13 43,12 43,46 ; 68,17 68,46 77,46 77,55 107,55 111,53 110,45 107,40
        98,29 92,25 89,12 85,10 82,0 78,5 76,20 ; 58,68 61,72 68,66 67,70 77,83
        77,46 43,46 43,63 49,63 ; 91,100 96,97 97,92 91,93 87,91 ; 77,71 77,83 92,86
        101,81 96,77 91,77 ; 0,47 9,74 28,70 43,63 43,12 41,13 36,9 31,14 31,17
        25,19 22,26 12,30 10,29 4,33
        """,
    ),
    "Monde": (
        244,
        "104235",
        """
        105,45 112,54 124,54 126,71 132,85 141,80 147,69 146,61 155,49 146,44 142,32
        131,32 125,27 113,29 105,39 / 149,77 152,76 153,66 149,70 ; 191,62 198,65
        199,63 193,61 189,49 190,48 192,51 195,49 193,42 203,38 205,28 211,31 218,29
        221,23 219,14 216,13 227,11 229,17 234,11 244,8 244,2 165,0 152,3 138,2
        137,12 145,19 144,22 149,24 144,27 142,32 148,47 155,46 160,38 165,38 173,51
        182,41 187,48 185,54 / 197,61 205,61 207,56 202,56 200,51 195,55 / 211,57
        211,61 218,64 218,59 ; 145,23 147,17 138,12 141,7 140,1 138,0 121,7 123,14
        120,16 114,10 110,15 116,21 111,23 111,28 114,29 124,23 134,29 150,29 154,26
        ; 0,3 3,15 14,10 23,12 29,18 30,26 39,38 60,52 64,51 57,44 57,40 51,42 50,35
        57,34 62,37 61,32 67,25 75,22 74,18 81,20 73,9 75,4 68,0 / 104,0 78,0 81,7
        87,11 90,6 102,3 ; 198,74 198,84 201,86 210,83 221,89 227,80 219,66 224,64
        218,59 217,70 215,66 211,65 ; 60,59 68,72 64,94 68,100 75,89 90,75 94,63
        75,48 68,47 63,50
        """,
    ),
}


@lru_cache(maxsize=None)
def _tracer_carte(nom: str) -> tuple[float, QPainterPath, list]:
    """Largeur d'une carte, contour d'ensemble et zones (couleur, tracé)."""

    largeur, couleurs, texte = CONTOURS[nom]
    ensemble = QPainterPath()
    zones = []

    for couleur, zone in zip(couleurs, texte.split(";")):
        trace = QPainterPath()
        for ile in zone.split("/"):
            points = [point.split(",") for point in ile.split()]
            trace.addPolygon(QPolygonF([QPointF(int(x), int(y)) for x, y in points]))
            trace.closeSubpath()
        zones.append((QColor(TERRES[int(couleur)]), trace))
        ensemble.addPath(trace)

    return largeur, ensemble, zones


@lru_cache(maxsize=16)
def _peindre_carte(nom: str, largeur: float, hauteur: float, ratio: float) -> QImage:
    """Carte d'un pays, centrée et sans déformation, peinte une seule fois."""

    image = QImage(
        math.ceil(largeur * ratio),
        math.ceil(hauteur * ratio),
        QImage.Format.Format_ARGB32_Premultiplied,
    )
    image.fill(0)

    largeur_carte, ensemble, zones = _tracer_carte(nom)
    echelle = 0.9 * min(largeur / largeur_carte, hauteur / 100)

    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.scale(ratio, ratio)
    painter.translate(largeur / 2, hauteur / 2)
    painter.scale(echelle, echelle)
    painter.translate(-largeur_carte / 2, -50)

    # Le contour, tracé dessous, comble aussi les écarts entre les zones.
    trait = QPen(QColor(COTE), 1.1 / echelle)
    trait.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    painter.setPen(trait)
    painter.setBrush(QColor(COTE))
    painter.drawPath(ensemble)

    painter.setPen(QPen(QColor(255, 255, 255, 170), 0.35 / echelle))
    for couleur, trace in zones:
        painter.setBrush(couleur)
        painter.drawPath(trace)
    painter.end()

    return image


def _dessiner_carte(painter: QPainter, nom: str, rect: QRectF) -> None:
    """Pose une carte dans `rect`, avec sa mer jusqu'aux bords."""

    # Deux fois plus fine que l'écran, elle reste nette une fois inclinée.
    ratio = 2 * painter.device().devicePixelRatioF()
    painter.fillRect(rect, QColor(MER))
    painter.drawImage(rect, _peindre_carte(nom, rect.width(), rect.height(), ratio))


# 3 -- Outils de dessin --------------------------------------------------------


def _degrade(x1: float, y1: float, x2: float, y2: float, *couleurs) -> QLinearGradient:
    """Dégradé d'un point à l'autre, réparti également entre les couleurs."""

    degrade = QLinearGradient(x1, y1, x2, y2)
    for k, couleur in enumerate(couleurs):
        degrade.setColorAt(k / (len(couleurs) - 1), QColor(couleur))
    return degrade


def _vertical(rect: QRectF, *couleurs) -> QLinearGradient:
    return _degrade(0, rect.top(), 0, rect.bottom(), *couleurs)


def _horizontal(rect: QRectF, *couleurs) -> QLinearGradient:
    return _degrade(rect.left(), 0, rect.right(), 0, *couleurs)


def _adoucir(t: float) -> float:
    """Passage progressif de 0 à 1."""

    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


# 4 -- Presse ------------------------------------------------------------------


@lru_cache(maxsize=None)
def _tracer_bati() -> QPainterPath:
    """Bâti en fonte : deux montants évasés reliés par une arche."""

    dehors = QPainterPath(QPointF(13, 48))
    dehors.cubicTo(19, 47, 20.5, 43, 20.5, 38)
    dehors.lineTo(20.5, 28)
    dehors.cubicTo(20.5, 17, 30, 13, 40, 12.5)
    dehors.lineTo(56, 12.5)
    dehors.cubicTo(66, 13, 75.5, 17, 75.5, 28)
    dehors.lineTo(75.5, 38)
    dehors.cubicTo(75.5, 43, 77, 47, 83, 48)
    dehors.closeSubpath()

    dedans = QPainterPath(QPointF(28.5, 48))
    dedans.lineTo(28.5, 29.5)
    dedans.cubicTo(28.5, 22.5, 35, 20.5, 42, 20.5)
    dedans.lineTo(54, 20.5)
    dedans.cubicTo(61, 20.5, 67.5, 22.5, 67.5, 29.5)
    dedans.lineTo(67.5, 48)
    dedans.closeSubpath()

    return dehors.subtracted(dedans)


def _dessiner_socle(painter: QPainter) -> None:
    """Pieds et table en acier, avec la feuille posée sous la platine."""

    # Pieds à volutes et ceinture.
    ceinture = QPainterPath(QPointF(14, 52))
    ceinture.cubicTo(15, 55, 13, 56.5, 10.5, HAUTEUR_PRESSE)
    ceinture.lineTo(23, HAUTEUR_PRESSE)
    ceinture.cubicTo(24, 55.5, 28, 54.6, 34, 54.6)
    ceinture.lineTo(62, 54.6)
    ceinture.cubicTo(68, 54.6, 72, 55.5, 73, HAUTEUR_PRESSE)
    ceinture.lineTo(85.5, HAUTEUR_PRESSE)
    ceinture.cubicTo(83, 56.5, 81, 55, 82, 52)
    ceinture.closeSubpath()
    painter.setPen(QPen(QColor(FONTE_SOMBRE), 0.6))
    painter.setBrush(_degrade(0, 51, 0, HAUTEUR_PRESSE, FONTE, FONTE_SOMBRE))
    painter.drawPath(ceinture)

    # Dessus de la table, vu légèrement d'en haut.
    dessus = QPolygonF(
        [QPointF(22, 43), QPointF(74, 43), QPointF(84, 48), QPointF(12, 48)]
    )
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(_degrade(12, 0, 84, 0, ACIER, ACIER_CLAIR, ACIER, ACIER_SOMBRE))
    painter.drawPolygon(dessus)

    feuille = QPolygonF(
        [QPointF(33, 44), QPointF(63, 44), QPointF(67, 48.1), QPointF(29, 48.1)]
    )
    painter.setBrush(_degrade(0, 44, 0, 48, PAPIER_OMBRE, PAPIER))
    painter.drawPolygon(feuille)


def _dessiner_tranche_table(painter: QPainter) -> None:
    """Chant de la table, avec son filet de laiton."""

    chant = QRectF(11, 48, 74, 4.6)
    painter.setPen(QPen(QColor(FONTE_SOMBRE), 0.6))
    painter.setBrush(_vertical(chant, FONTE_CLAIRE, FONTE, FONTE_SOMBRE))
    painter.drawRoundedRect(chant, 1.2, 1.2)
    painter.setPen(QPen(QColor(LAITON), 0.7))
    painter.drawLine(QPointF(13.5, 50.4), QPointF(82.5, 50.4))


def _dessiner_tirage(painter: QPainter) -> None:
    """Avant de la feuille, qui retombe devant la table : une carte du monde."""

    devant = QPainterPath(QPointF(29, 48))
    devant.lineTo(67, 48)
    devant.cubicTo(67.5, 52, 67.2, 56, 68, 60.6)
    devant.quadTo(48, 61.6, 28, 60.6)
    devant.cubicTo(28.8, 56, 28.5, 52, 29, 48)
    painter.fillPath(devant.translated(0.8, 1.2), QColor(8, 14, 34, 80))
    painter.fillPath(devant, _degrade(0, 48, 0, 61, "#FFFFFF", PAPIER, "#DCE4F1"))
    cadre = QRectF(30.4, 47.6, 35.2, 11.8)
    _dessiner_carte(painter, "Monde", cadre)


def _dessiner_platine(painter: QPainter, descente: float) -> None:
    """Vis filetée et platine, abaissées de `descente` pixels."""

    vis = QRectF(45, 19, 6, 12 + descente)
    painter.setPen(QPen(QColor(FONTE_SOMBRE), 0.5))
    painter.setBrush(_horizontal(vis, ACIER_SOMBRE, ACIER_CLAIR, ACIER, ACIER_SOMBRE))
    painter.drawRect(vis)
    painter.setPen(QPen(QColor(40, 50, 72, 190), 0.75))
    for k in range(9):
        y = 18.4 + 2.2 * k + descente % 2.2
        if 20 < y < vis.bottom() - 0.8:
            painter.drawLine(QPointF(45.3, y + 0.7), QPointF(50.7, y - 0.7))

    # Collier et nervures, puis plateau.
    y = 30.0 + descente
    collier = QPolygonF(
        [QPointF(42, y), QPointF(54, y), QPointF(62, y + 3.6), QPointF(34, y + 3.6)]
    )
    painter.setPen(QPen(QColor(FONTE_SOMBRE), 0.6))
    painter.setBrush(_degrade(34, 0, 62, 0, FONTE_CLAIRE, FONTE, FONTE_SOMBRE))
    painter.drawPolygon(collier)
    plateau = QRectF(31, y + 3.4, 34, 4.2)
    painter.setBrush(_horizontal(plateau, FONTE_REFLET, FONTE_CLAIRE, FONTE))
    painter.drawRoundedRect(plateau, 0.9, 0.9)
    painter.setPen(QPen(QColor(LAITON), 0.6))
    painter.drawLine(QPointF(32.5, y + 5.6), QPointF(63.5, y + 5.6))


def _dessiner_bati(painter: QPainter) -> None:
    """Bâti, son arête éclairée, son filet de laiton et son médaillon."""

    bati = _tracer_bati()
    painter.setPen(QPen(QColor(FONTE_SOMBRE), 0.7))
    painter.setBrush(_degrade(18, 10, 80, 46, FONTE_CLAIRE, FONTE, FONTE, FONTE_SOMBRE))
    painter.drawPath(bati)

    # Lumière sur l'arête supérieure gauche.
    reflet = QPainterPath(QPointF(21.6, 40))
    reflet.lineTo(21.6, 28)
    reflet.cubicTo(21.6, 18, 30.5, 14, 40, 13.6)
    reflet.lineTo(55, 13.6)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(QPen(_degrade(21, 40, 56, 13, FONTE_CLAIRE, FONTE_REFLET), 0.9))
    painter.drawPath(reflet)

    # Filet au milieu de la fonte, interrompu par le médaillon.
    painter.setPen(QPen(QColor(LAITON), 0.75))
    for sens in (-1, 1):
        filet = QPainterPath(QPointF(48 + sens * 23.4, 43))
        filet.lineTo(48 + sens * 23.4, 28.8)
        filet.cubicTo(
            QPointF(48 + sens * 23.4, 19.8),
            QPointF(48 + sens * 15.6, 16.9),
            QPointF(48 + sens * 7.5, 16.5),
        )
        painter.drawPath(filet)

    # Médaillon : une rose des vents.
    painter.setPen(QPen(QColor(LAITON_SOMBRE), 0.7))
    painter.setBrush(_degrade(43, 11, 53, 22, LAITON_CLAIR, LAITON, LAITON_SOMBRE))
    painter.drawEllipse(QPointF(48, 16.5), 5.4, 5.4)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(FONTE))
    painter.drawEllipse(QPointF(48, 16.5), 4.0, 4.0)
    painter.setBrush(QColor(LAITON_CLAIR))
    rose = [
        QPointF(48 + r * math.sin(a), 16.5 - r * math.cos(a))
        for k in range(8)
        for r, a in ((3.5 if k % 2 == 0 else 1.0, k * math.pi / 4),)
    ]
    painter.drawPolygon(QPolygonF(rose))


def _dessiner_levier(painter: QPainter, rotation: float, descente: float) -> None:
    """
    Levier à boules, vu presque de profil : il se raccourcit en tournant.

    `rotation` est donnée en demi-tours : à 0 comme à 1, il est vu en entier.
    """

    y = 6.0 + 0.35 * descente
    angle = math.pi * rotation + 0.16
    dx, dy = 36.0 * math.cos(angle), 2.6 * math.sin(angle)

    # Tige de la vis, entre le bâti et le moyeu.
    tige = QRectF(45.6, y, 4.8, 12.4 - y)
    painter.setPen(QPen(QColor(FONTE_SOMBRE), 0.5))
    painter.setBrush(_horizontal(tige, ACIER_SOMBRE, ACIER_CLAIR, ACIER_SOMBRE))
    painter.drawRect(tige)

    def bras(sens: int) -> None:
        bout = QPointF(48 + sens * dx, y + sens * dy)
        centre = QPointF(48, y)
        rond = Qt.PenCapStyle.RoundCap
        plein = Qt.PenStyle.SolidLine
        for couleur, epaisseur, decalage in (
            (FONTE_SOMBRE, 3.2, 0.0),
            (ACIER, 2.2, 0.0),
            (ACIER_CLAIR, 0.8, -0.5),
        ):
            haut = QPointF(0, decalage)
            painter.setPen(QPen(QColor(couleur), epaisseur, plein, rond))
            painter.drawLine(centre + haut, bout + haut)

        rayon = 3.4 + 0.35 * sens * math.sin(angle)
        boule = QRadialGradient(bout - QPointF(1.1, 1.2), rayon * 1.7)
        boule.setColorAt(0.0, QColor(LAITON_CLAIR))
        boule.setColorAt(0.45, QColor(LAITON))
        boule.setColorAt(1.0, QColor(LAITON_SOMBRE))
        painter.setPen(QPen(QColor(LAITON_SOMBRE), 0.5))
        painter.setBrush(boule)
        painter.drawEllipse(bout, rayon, rayon)

    # Le bras éloigné passe derrière le moyeu, le bras proche devant.
    proche = 1 if math.sin(angle) >= 0 else -1
    bras(-proche)
    moyeu = QRectF(43.6, y - 3.0, 8.8, 6.0)
    painter.setPen(QPen(QColor(LAITON_SOMBRE), 0.6))
    painter.setBrush(_horizontal(moyeu, LAITON, LAITON_CLAIR, LAITON, LAITON_SOMBRE))
    painter.drawRoundedRect(moyeu, 1.8, 1.8)
    bras(proche)


def dessiner_presse(painter: QPainter, rotation: float, pression: float) -> None:
    """
    Presse à vis en fonte et laiton, vue de face.

    `pression` va de 0 (platine relevée) à 1 (platine contre le papier).
    """

    descente = COURSE_PLATINE * pression

    # Ombres sur le mur et sur l'établi.
    painter.fillPath(_tracer_bati().translated(1.8, 1.6), QColor(8, 20, 48, 30))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(50, 25, 10, 85))
    painter.drawEllipse(QRectF(6, HAUTEUR_PRESSE - 2.6, 88, 5.2))

    _dessiner_socle(painter)
    _dessiner_platine(painter, descente)
    _dessiner_bati(painter)
    _dessiner_tranche_table(painter)
    _dessiner_tirage(painter)
    _dessiner_levier(painter, rotation, descente)


# 5 -- Cartes qui sèchent ------------------------------------------------------


# Pays, largeur et hauteur de la feuille, inclinaison au repos (en degrés).
FEUILLES = (
    ("France", 40.0, 39.0, -2.2),
    ("Italie", 35.0, 41.0, 1.6),
    ("Australie", 44.0, 38.0, -1.2),
)


def dessiner_feuilles(
    painter: QPainter,
    largeur: float,
    nombre: int,
    temps: float,
    souffle: float,
    ficelle: QColor,
) -> None:
    """
    Cartes pendues à un fil de `largeur` pixels, dont l'origine est le crochet de
    gauche. `souffle`, de 0 à 1, les fait se balancer doucement.
    """

    creux = 4.0

    def fil(x: float) -> float:
        t = x / largeur
        return 4 * creux * t * (1 - t)

    trace = QPainterPath(QPointF(0, 0))
    trace.quadTo(QPointF(largeur / 2, 2 * creux), QPointF(largeur, 0))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(QPen(QColor(8, 20, 48, 28), 1.0))
    painter.drawPath(trace.translated(1.2, 1.8))
    painter.setPen(QPen(ficelle, 1.1))
    painter.drawPath(trace)

    # Crochets de laiton.
    for x in (0.0, largeur):
        painter.setPen(QPen(QColor(LAITON_SOMBRE), 0.6))
        painter.setBrush(_degrade(x - 2, -2, x + 2, 2, LAITON_CLAIR, LAITON))
        painter.drawEllipse(QPointF(x, 0), 2.1, 2.1)

    pas = largeur / nombre
    for k, (nom, l, h, repos) in enumerate(FEUILLES[:nombre]):
        x = pas * (k + 0.5)
        painter.save()
        painter.translate(x, fil(x))
        painter.rotate(repos + 2.6 * souffle * math.sin(2.1 * temps + 1.3 * k))

        feuille = QRectF(-l / 2, 1.5, l, h)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(8, 20, 48, 40))
        painter.drawRoundedRect(feuille.translated(1.2, 1.8), 1.2, 1.2)
        painter.setBrush(QColor(PAPIER))
        painter.drawRoundedRect(feuille, 1.2, 1.2)

        _dessiner_carte(painter, nom, feuille.adjusted(2.6, 3.6, -2.6, -2.6))

        # Pince.
        pince = QRectF(-1.7, -2.2, 3.4, 6.4)
        painter.setPen(QPen(QColor("#8E3A47"), 0.5))
        painter.setBrush(_horizontal(pince, "#FF9C93", "#E5606A", "#B9414F"))
        painter.drawRoundedRect(pince, 0.9, 0.9)
        painter.restore()


# 6 -- Billet à talons ---------------------------------------------------------


def decouper_billet(zone: QRectF, plis: list) -> QPainterPath:
    """Contour d'un billet, avec deux encoches face à face à chaque pli."""

    billet = QPainterPath()
    billet.addRoundedRect(zone, RAYON, RAYON)
    encoches = QPainterPath()
    for x in plis:
        for y in (zone.top(), zone.bottom()):
            encoches.addEllipse(QPointF(x, y), ENCOCHE, ENCOCHE)
    return billet.subtracted(encoches)


def dessiner_papier(
    painter: QPainter, zone: QRectF, plis: list, couleurs: dict, eclat: float = 0.0
) -> None:
    """
    Billet vierge : son ombre, son papier, ses talons et l'établi du premier.

    `eclat`, de 0 à 1, l'éclaircit et renforce son ombre sous la souris.
    """

    billet = decouper_billet(zone, plis)

    # -- Ombre -------------------------------------------------------------------
    painter.setPen(Qt.PenStyle.NoPen)
    for decalage, alpha in ((2.4, 16), (1.3, 26)):
        painter.setBrush(QColor(30, 35, 70, round(alpha + 14 * eclat)))
        painter.drawPath(billet.translated(0, decalage))

    # -- Papier et talons --------------------------------------------------------
    painter.setBrush(melanger(couleurs["accent"], "#FFFFFF", 0.09 * eclat))
    painter.drawPath(billet)
    bouts = [zone.left(), *plis, zone.right()]
    talons = [(bouts[0], bouts[1])] + ([(bouts[2], bouts[3])] if plis[1:] else [])
    for gauche, droite in talons:
        talon = QPainterPath()
        talon.addRect(QRectF(gauche, zone.top(), droite - gauche, zone.height()))
        painter.setBrush(couleurs["talon_bloc"])
        painter.drawPath(billet.intersected(talon))

    # -- Établi ------------------------------------------------------------------
    dessus = QRectF(
        zone.left(), zone.bottom() - HAUTEUR_ETABLI, plis[0] - zone.left(), 4.5
    )
    chant = QRectF(dessus.left(), dessus.bottom(), dessus.width(), 20)
    for partie, couleur in zip((dessus, chant), BOIS):
        trace = QPainterPath()
        trace.addRect(partie)
        painter.setBrush(QColor(couleur))
        painter.drawPath(billet.intersected(trace))


def dessiner_decoupe(
    painter: QPainter, zone: QRectF, plis: list, couleurs: dict, eclat: float = 0.0
) -> None:
    """Perforation de chaque pli, puis bord du billet."""

    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(
        QPen(couleurs["fond"], 1.6, Qt.PenStyle.DotLine, Qt.PenCapStyle.RoundCap)
    )
    for x in plis:
        painter.drawLine(
            QPointF(x, zone.top() + ENCOCHE + 4),
            QPointF(x, zone.bottom() - ENCOCHE - 3),
        )
    painter.setPen(QPen(melanger(couleurs["accent"], ENCRE, 0.22 + 0.2 * eclat), 1.0))
    painter.drawPath(decouper_billet(zone, plis))


# 7 -- Bouton ------------------------------------------------------------------


class BoutonCreationCartes(QPushButton):
    """
    Bouton de création des cartes : un billet, avec un atelier sur ses talons.

    À gauche, une presse à vis imprime une carte du monde ; à droite, des cartes de
    pays sèchent sur un fil. Leur nombre s'adapte à la place disponible.

    Au survol, la presse enchaîne les tirages et les feuilles se balancent. Quand la
    souris repart, le tirage en cours se termine : rien ne s'arrête brusquement.
    """

    def __init__(self, fonction_traduction=None, parent=None):

        super().__init__(parent)

        self.fonction_traduction = fonction_traduction
        self.couleurs = couleurs_onglet(style=1)

        self.setMinimumWidth(280)
        self.setFixedHeight(HAUTEUR_BOUTON)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        self._survole = False
        self._focus_clavier = False
        self._temps = 0.0
        self._tirage = 0.0  # avancement du tirage en cours, de 0 à 1
        self._eclat = 0.0  # effet du survol, de 0 à 1

        self._minuterie = QTimer(self)
        self._minuterie.setTimerType(Qt.TimerType.PreciseTimer)
        self._minuterie.setInterval(16)
        self._minuterie.timeout.connect(self._actualiser)
        self._chronometre = QElapsedTimer()

        if self.fonction_traduction is not None:
            self.set_langue()
        else:
            self.setText("Créer les cartes")

    # 7.1 -- Langue ------------------------------------------------------------

    def set_langue(self) -> None:
        """Met à jour le libellé et l'infobulle."""

        texte = self.fonction_traduction("bouton_publier_cartes")
        self.setText(texte)
        self.setAccessibleName(texte)
        self.setToolTip(self.fonction_traduction("description_bouton_publier_cartes"))

    def set_couleurs(self, couleurs: dict) -> None:
        """Applique les couleurs renvoyées par ``couleurs_onglet``."""

        self.couleurs = couleurs
        self.update()

    # 7.2 -- Animation ---------------------------------------------------------

    def _actualiser(self) -> None:

        self._avancer(min(self._chronometre.restart() / 1000, 0.05))
        self.update()

    def _avancer(self, delta: float) -> None:
        """Fait évoluer la scène de `delta` secondes."""

        self._temps += delta

        cible = 1.0 if self._survole else 0.0
        self._eclat += (cible - self._eclat) * (1 - math.exp(-delta / 0.16))

        # Un tirage commencé va toujours à son terme.
        if self._survole or self._tirage > 0:
            self._tirage += delta / DUREE_TIRAGE
            if self._tirage >= 1:
                self._tirage = self._tirage - 1 if self._survole else 0.0

        if not self._survole and self._tirage == 0 and self._eclat < 0.004:
            self._eclat = 0.0
            self._minuterie.stop()

    def _pression(self) -> float:
        """Position de la platine : elle descend, appuie un instant puis remonte."""

        t = self._tirage
        return _adoucir((t - 0.04) / 0.36) - _adoucir((t - 0.52) / 0.36)

    # 7.3 -- Événements --------------------------------------------------------

    def _survoler(self, actif: bool) -> None:

        self._survole = actif
        if actif and not self._minuterie.isActive():
            self._chronometre.start()
            self._minuterie.start()

    def enterEvent(self, event) -> None:

        self._survoler(self.isEnabled())
        super().enterEvent(event)

    def leaveEvent(self, event) -> None:

        self._survoler(False)
        super().leaveEvent(event)

    def hideEvent(self, event) -> None:
        """Le bouton laisse la place à la progression : il reviendra au repos."""

        self._survole = False
        self._tirage = self._eclat = 0.0
        self._minuterie.stop()
        super().hideEvent(event)

    def focusInEvent(self, event) -> None:
        """Le cadre de focus n'est utile qu'au clavier, pas après un clic."""

        self._focus_clavier = event.reason() in (
            Qt.FocusReason.TabFocusReason,
            Qt.FocusReason.BacktabFocusReason,
        )
        super().focusInEvent(event)

    # 7.4 -- Dessin ------------------------------------------------------------

    def _police(self, taille: float) -> QFont:
        """Police du libellé, à la taille donnée."""

        police = QFont(self.font())
        police.setWeight(QFont.Weight.Bold)
        police.setPointSizeF(taille)
        return police

    def _dessiner_texte(self, painter: QPainter, zone: QRectF) -> None:
        """Libellé, réduit puis coupé s'il manque vraiment de place."""

        taille = 16.0
        while taille > 10 and (
            QFontMetricsF(self._police(taille)).horizontalAdvance(self.text())
            > zone.width() - 24
        ):
            taille -= 0.5
        police = self._police(taille)
        mesure = QFontMetricsF(police)

        # Cachets de voyage, à l'encre pâle, quand le libellé leur laisse la place.
        libre = (zone.width() - mesure.horizontalAdvance(self.text())) / 2
        if libre > 90:
            for sens, angle in ((-1, -12), (1, 10)):
                centre = zone.center() + QPointF(
                    sens * (zone.width() / 2 - min(72.0, libre / 2)), 3 * sens
                )
                dessiner_cachet(painter, centre, 21, angle, QColor("#FFFFFF"), alpha=62)

        painter.setFont(police)
        painter.setPen(QColor("#FFFFFF"))
        painter.drawText(
            zone,
            Qt.AlignmentFlag.AlignCenter,
            mesure.elidedText(
                self.text(), Qt.TextElideMode.ElideRight, zone.width() - 24
            ),
        )

    def paintEvent(self, event) -> None:

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        if not self.isEnabled():
            painter.setOpacity(0.55)

        zone = QRectF(self.rect()).adjusted(1, 1, -1, -4)
        if self.isDown():
            zone.translate(0, 1.5)

        # Feuilles : autant que possible, sans gêner le libellé.
        libelle = QFontMetricsF(self._police(16.0)).horizontalAdvance(self.text())
        libre = zone.width() - LARGEUR_TALON - libelle - 2 * MARGE_FEUILLES - 32
        nombre = max(0, min(len(FEUILLES), int(libre // PAS_FEUILLES)))
        plis = [zone.left() + LARGEUR_TALON]
        if nombre:
            plis.append(zone.right() - nombre * PAS_FEUILLES - 2 * MARGE_FEUILLES)
        dessiner_papier(painter, zone, plis, self.couleurs, self._eclat)
        dessiner_decoupe(painter, zone, plis, self.couleurs, self._eclat)

        # Presse, posée sur l'établi.
        painter.save()
        painter.translate(
            zone.left() + (LARGEUR_TALON - LARGEUR_PRESSE) / 2,
            zone.bottom() - HAUTEUR_ETABLI + 3 - HAUTEUR_PRESSE,
        )
        pression = self._pression()
        dessiner_presse(painter, rotation=pression, pression=pression)
        painter.restore()

        if nombre:
            painter.save()
            painter.translate(plis[1] + MARGE_FEUILLES, zone.top() + 11)
            dessiner_feuilles(
                painter,
                nombre * PAS_FEUILLES,
                nombre,
                self._temps,
                self._eclat,
                ficelle=self.couleurs["texte_doux"],
            )
            painter.restore()

        droite = plis[1] if nombre else zone.right()
        self._dessiner_texte(
            painter, QRectF(plis[0], zone.top(), droite - plis[0], zone.height())
        )

        if self.hasFocus() and self._focus_clavier:
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(QPen(QColor("#FFFFFF"), 1.4, Qt.PenStyle.DotLine))
            painter.drawRoundedRect(
                QRectF(plis[0], zone.top(), droite - plis[0], zone.height()).adjusted(
                    8, 6, -8, -6
                ),
                7,
                7,
            )
        painter.end()


# 8 -- Test autonome -----------------------------------------------------------


if __name__ == "__main__":

    import sys

    app = QApplication(sys.argv)

    fenetre = QWidget()
    fenetre.setWindowTitle("Test – Bouton de création des cartes")
    disposition = QVBoxLayout(fenetre)
    disposition.setContentsMargins(24, 24, 24, 24)
    disposition.setSpacing(16)
    disposition.addWidget(QLabel("Survole un bouton pour lancer la presse."))

    # Largeurs usuelles : le nombre de cartes sur le fil s'adapte.
    for largeur in (880, 640, 460, 320):
        bouton = BoutonCreationCartes()
        bouton.setFixedWidth(largeur)
        disposition.addWidget(bouton)

    fenetre.show()
    sys.exit(app.exec())
