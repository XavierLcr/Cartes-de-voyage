################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_1                                #
# Onglet 4.1.4 – Lumières des pays, liaisons et noms                           #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from functools import lru_cache

import numpy as np
from PyQt6.QtCore import QLineF, QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QBrush,
    QColor,
    QFont,
    QFontMetricsF,
    QLinearGradient,
    QPainter,
    QPen,
    QPixmap,
    QRadialGradient,
)

from _0_Utilitaires._0_3_fonctions_utiles_pyqt6 import _QColor_avec_alpha
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_1.onglet_4_1_1_theme import (
    LISSAGE,
    RESEAU,
    TEXTE,
    TEXTE_DISCRET,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_3.onglet_4_3_8_dessin import (
    police_technique,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_4.onglet_4_4_10_outils import melanger


def _image_vide(largeur: float, hauteur: float, ratio: float) -> QPixmap:
    """Image transparente à la densité de l'écran."""

    image = QPixmap(max(1, round(largeur * ratio)), max(1, round(hauteur * ratio)))
    image.setDevicePixelRatio(ratio)
    image.fill(Qt.GlobalColor.transparent)

    return image


# 1 -- Lumières des pays -------------------------------------------------------


# Étendue du halo, en rayons du point
_HALO = 5.2


@lru_cache(maxsize=256)
def _image_lumiere(
    couleur: str, rayon: float, allumee: bool, ratio: float
) -> tuple[QPixmap, float]:
    """Point lumineux d'un pays visité, ou balise éteinte d'un autre pays.

    Renvoie l'image et son demi-côté.
    """

    demi = rayon * _HALO if allumee else rayon + 1.5
    image = _image_vide(2 * demi, 2 * demi, ratio)
    centre = QPointF(demi, demi)
    teinte = QColor(couleur)

    painter = QPainter(image)
    painter.setRenderHints(LISSAGE)
    painter.setPen(Qt.PenStyle.NoPen)

    if allumee:
        halo = QRadialGradient(centre, demi)
        for position, alpha in ((0, 175), (0.18, 120), (0.42, 42), (0.7, 10), (1, 0)):
            halo.setColorAt(position, _QColor_avec_alpha(teinte, alpha))
        painter.setBrush(halo)
        painter.drawEllipse(centre, demi, demi)

        coeur = QRadialGradient(centre, rayon)
        coeur.setColorAt(0.0, QColor("#FFFFFF"))
        coeur.setColorAt(0.42, melanger(teinte, "#FFFFFF", 0.82))
        coeur.setColorAt(0.78, teinte)
        coeur.setColorAt(1.0, _QColor_avec_alpha(teinte, 210))
        painter.setBrush(coeur)
        painter.drawEllipse(centre, rayon, rayon)
    else:
        painter.setBrush(melanger("#0B1230", teinte, 0.22))
        painter.setPen(QPen(_QColor_avec_alpha(teinte, 165), max(0.8, rayon * 0.34)))
        painter.drawEllipse(centre, rayon * 0.8, rayon * 0.8)

    painter.end()
    return image, demi


def dessiner_lumieres(
    painter: QPainter,
    positions: list,
    couleurs: list[str],
    rayons: list[float],
    allumages: list[float],
    opacites: list[float],
    ratio: float,
) -> None:
    """Dessine les pays, les lumières des pays visités par-dessus les autres.

    allumages : de 0 (éteint) à 1 (pleine lumière) pour chaque pays.
    """

    for allumee in (False, True):
        for (x, y), couleur, rayon, allumage, opacite in zip(
            positions, couleurs, rayons, allumages, opacites, strict=True
        ):
            if allumee and allumage <= 0 or not allumee and allumage >= 1:
                continue
            image, demi = _image_lumiere(couleur, rayon, allumee, ratio)
            painter.setOpacity(opacite * (allumage if allumee else 1.0))
            painter.drawPixmap(QPointF(x - demi, y - demi), image)

    painter.setOpacity(1.0)


# 2 -- Liaisons ----------------------------------------------------------------


def dessiner_liaisons_eteintes(
    painter: QPainter, segments: np.ndarray, opacite: float, epaisseur: float
) -> None:
    """Dessine d'un seul coup les frontières entre pays non visités."""

    if not len(segments):
        return

    painter.setPen(
        QPen(_QColor_avec_alpha(QColor(RESEAU), round(62 * opacite)), epaisseur)
    )
    painter.drawLines([QLineF(*segment) for segment in segments.tolist()])


@lru_cache(maxsize=4096)
def _teintes_liaison(
    couleurs: tuple[str, str], eclats: tuple[float, float], renforcee: bool
) -> tuple[list, list]:
    """Dégradés du filament et de son halo, d'un pays à l'autre."""

    eclat_1, eclat_2 = eclats
    double = min(eclats) > 0
    trait, halo = [], []

    for t in (0.0, 1.0) if double else (0.0, 0.3, 0.6, 1.0):
        if double:
            alpha = 235 * (eclat_1 + (eclat_2 - eclat_1) * t)
        else:
            proche = 1 - t if eclat_1 > 0 else t
            alpha = 26 + 175 * max(eclats) * proche**1.6
        if renforcee:
            alpha = min(255, alpha + 45)

        couleur = melanger(couleurs[0], couleurs[1], t)
        claire = melanger(couleur, "#FFFFFF", 0.25)
        trait.append((t, _QColor_avec_alpha(claire, round(alpha))))
        halo.append((t, _QColor_avec_alpha(couleur, round(alpha * 0.25))))

    return trait, halo


def dessiner_liaison(
    painter: QPainter,
    segment: list[float],
    couleurs: tuple[str, str],
    eclats: tuple[float, float],
    epaisseur: float,
    renforcee: bool = False,
) -> None:
    """Dessine un filament lumineux entre deux pays.

    eclats : lumière à chaque bout. Vers un pays non visité, elle s'éteint
    progressivement.
    """

    ligne = QLineF(*segment)
    degrade = QLinearGradient(ligne.p1(), ligne.p2())
    trait, halo = _teintes_liaison(couleurs, eclats, renforcee)

    if min(eclats) > 0 or renforcee:
        degrade.setStops(halo)
        painter.setPen(QPen(QBrush(degrade), epaisseur * 4.2))
        painter.drawLine(ligne)

    degrade.setStops(trait)
    painter.setPen(QPen(QBrush(degrade), epaisseur * (1.5 if renforcee else 1.0)))
    painter.drawLine(ligne)


# 3 -- Noms des pays -----------------------------------------------------------


@lru_cache(maxsize=1024)
def image_nom(texte: str, visite: bool, ratio: float) -> QPixmap:
    """Nom d'un pays, cerné de sombre pour rester lisible sur la carte."""

    police = QFont(police_technique())
    police.setPixelSize(11)
    police.setWeight(QFont.Weight.DemiBold if visite else QFont.Weight.Normal)

    taille = QFontMetricsF(police).size(0, texte)
    largeur, hauteur = taille.width() + 6, taille.height() + 4
    image = _image_vide(largeur, hauteur, ratio)
    cadre = QRectF(0, 0, largeur, hauteur)

    painter = QPainter(image)
    painter.setRenderHints(LISSAGE)
    painter.setFont(police)
    painter.setPen(QColor(4, 8, 24, 130))
    for dx in (-1.2, 0, 1.2):
        for dy in (-1.2, 0, 1.2):
            painter.drawText(
                cadre.translated(dx, dy), Qt.AlignmentFlag.AlignCenter, texte
            )
    painter.setPen(QColor(TEXTE if visite else TEXTE_DISCRET))
    painter.drawText(cadre, Qt.AlignmentFlag.AlignCenter, texte)
    painter.end()

    return image


def placer_noms(
    points: np.ndarray,
    tailles: np.ndarray,
    ordre: np.ndarray,
    visites: np.ndarray,
    ecart: float,
    periode: float,
) -> tuple[np.ndarray, np.ndarray]:
    """Place les noms autour de leur point sans qu'ils se chevauchent.

    points : positions en pixels, sur un monde de largeur ``periode`` ;
    ordre : pays du plus au moins prioritaire ; ecart : distance entre un point
    et son nom. Renvoie les noms retenus et le décalage de leur coin par
    rapport à leur point.
    """

    montres = np.zeros(len(points), dtype=bool)
    places = np.zeros((len(points), 2))
    centres = np.full((len(points), 2), np.inf)
    demis = tailles / 2 - 2

    def recouvrements(autres: np.ndarray, essais: np.ndarray, reserve) -> np.ndarray:
        """Indique, pour chaque essai, quels éléments seraient recouverts."""

        ecarts = autres[:, None] - essais
        ecarts[..., 0] = (ecarts[..., 0] + periode / 2) % periode - periode / 2
        return (np.abs(ecarts) < reserve).all(axis=2)

    for i in ordre:
        largeur, hauteur = tailles[i] / 2

        # Au-dessous, au-dessus, à droite puis à gauche
        decalages = np.array(
            [
                (0, ecart - 2 + hauteur),
                (0, 2 - ecart - hauteur),
                (ecart + largeur, 0),
                (-ecart - largeur, 0),
            ]
        )
        essais = points[i] + decalages

        poses = np.flatnonzero(montres)
        reserve = (demis[poses] + demis[i])[:, None]
        sur_un_nom = recouvrements(centres[poses], essais, reserve).any(axis=0)
        caches = recouvrements(points, essais, demis[i] + 2.5)
        libres = ~sur_un_nom & ~caches.any(axis=0)

        # Un pays visité peut masquer un point éteint, jamais une lumière
        if visites[i] and not libres.any():
            libres = ~sur_un_nom & ~caches[visites].any(axis=0)

        if libres.any():
            choix = int(np.argmax(libres))
            montres[i], centres[i] = True, essais[choix]
            places[i] = decalages[choix] - tailles[i] / 2

    return montres, places


# 4 -- Étiquette du pays survolé -----------------------------------------------


def dessiner_etiquette(
    painter: QPainter,
    ancre: QPointF,
    ecart: float,
    zone: QRectF,
    nom: str,
    couleur: str,
    drapeau: QPixmap,
) -> None:
    """Dessine l'étiquette de verre d'un pays, au-dessus ou au-dessous de lui."""

    police = QFont(police_technique())
    police.setPixelSize(14)
    police.setWeight(QFont.Weight.DemiBold)

    marge, hauteur = 10.0, 32.0
    taille_drapeau = drapeau.deviceIndependentSize()
    reserve = 0.0 if drapeau.isNull() else taille_drapeau.width() + 8

    metrics = QFontMetricsF(police)
    nom = metrics.elidedText(
        nom, Qt.TextElideMode.ElideRight, zone.width() - reserve - 2 * marge - 12
    )
    largeur = metrics.horizontalAdvance(nom) + reserve + 2 * marge + 2

    dessous = ancre.y() - ecart - 9 - hauteur < zone.top() + 4
    haut = ancre.y() + ecart + 9 if dessous else ancre.y() - ecart - 9 - hauteur
    gauche = ancre.x() - largeur / 2
    gauche = max(zone.left() + 6, min(zone.right() - 6 - largeur, gauche))
    cadre = QRectF(gauche, haut, largeur, hauteur)

    # Tige reliant l'étiquette au pays
    bord = cadre.top() if dessous else cadre.bottom()
    painter.setPen(QPen(_QColor_avec_alpha(QColor(couleur), 220), 1.4))
    painter.drawLine(
        QPointF(ancre.x(), ancre.y() + (ecart if dessous else -ecart)),
        QPointF(ancre.x(), bord),
    )

    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(0, 0, 0, 70))
    painter.drawRoundedRect(cadre.translated(0, 2).adjusted(-1, -1, 1, 1), 8, 8)
    painter.setBrush(QColor(12, 20, 52, 238))
    painter.setPen(QPen(_QColor_avec_alpha(QColor(couleur), 235), 1.3))
    painter.drawRoundedRect(cadre, 7, 7)

    if reserve:
        haut_drapeau = cadre.center().y() - taille_drapeau.height() / 2
        painter.drawPixmap(QPointF(cadre.left() + marge, haut_drapeau), drapeau)

    painter.setFont(police)
    painter.setPen(QColor(TEXTE))
    painter.drawText(
        cadre.adjusted(marge + reserve, 0, -marge + 2, -1),
        Qt.AlignmentFlag.AlignVCenter
        | Qt.AlignmentFlag.AlignAbsolute
        | Qt.AlignmentFlag.AlignLeft,
        nom,
    )
