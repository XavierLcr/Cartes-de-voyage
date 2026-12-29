################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_1                                #
# Onglet 4.1.4 – Épingles des pays, liaisons et noms                           #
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
    ENCRE,
    ENCRE_DISCRETE,
    LISSAGE,
    PORCELAINE,
    PORCELAINE_OMBRE,
    TERRE,
    police_marine,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_4.onglet_4_4_10_outils import (
    degrade_vertical,
    dessiner_tache,
    melanger,
)


def _image_vide(largeur: float, hauteur: float, ratio: float) -> QPixmap:
    """Image transparente à la densité de l'écran."""

    image = QPixmap(max(1, round(largeur * ratio)), max(1, round(hauteur * ratio)))
    image.setDevicePixelRatio(ratio)
    image.fill(Qt.GlobalColor.transparent)

    return image


# 1 -- Épingles des pays -------------------------------------------------------


@lru_cache(maxsize=256)
def _image_epingle(
    couleur: str, rayon: float, visite: bool, ratio: float
) -> tuple[QPixmap, float]:
    """Épingle à tête émaillée d'un pays visité, ou simple repère d'un autre pays.

    Renvoie l'image et son demi-côté.
    """

    demi = rayon * 2 + 2 if visite else rayon + 1.5
    image = _image_vide(2 * demi, 2 * demi, ratio)
    centre = QPointF(demi, demi)
    teinte = QColor(couleur)

    painter = QPainter(image)
    painter.setRenderHints(LISSAGE)
    painter.setPen(Qt.PenStyle.NoPen)

    if visite:
        ombre = centre + QPointF(rayon * 0.3, rayon * 0.5)
        dessiner_tache(
            painter,
            ombre,
            rayon * 1.7,
            rayon * 1.6,
            QColor(16, 32, 52, 150),
            coeur=0.45,
        )

        # Collerette claire, qui détache la tête de la carte
        painter.setBrush(QColor(PORCELAINE))
        painter.drawEllipse(centre, rayon + 0.9, rayon + 0.9)

        # Tête bombée, éclairée en haut à gauche
        tete = QRadialGradient(centre, rayon, centre - QPointF(rayon, rayon) * 0.38)
        tete.setColorAt(0.0, melanger(teinte, "#FFFFFF", 0.6))
        tete.setColorAt(0.5, teinte)
        tete.setColorAt(1.0, melanger(teinte, ENCRE, 0.45))
        painter.setBrush(tete)
        painter.drawEllipse(centre, rayon, rayon)
    else:
        painter.setBrush(melanger(TERRE, teinte, 0.12))
        painter.setPen(
            QPen(
                _QColor_avec_alpha(melanger(teinte, ENCRE, 0.25), 215),
                max(0.8, rayon * 0.34),
            )
        )
        painter.drawEllipse(centre, rayon * 0.8, rayon * 0.8)

    painter.end()
    return image, demi


def dessiner_epingles(
    painter: QPainter,
    positions: list,
    couleurs: list[str],
    rayons: list[float],
    poses: list[float],
    opacites: list[float],
    ratio: float,
) -> None:
    """Dessine les pays, les épingles des pays visités par-dessus les repères.

    poses : de 0 (simple repère) à 1 (épingle posée) pour chaque pays.
    """

    for visite in (False, True):
        for (x, y), couleur, rayon, pose, opacite in zip(
            positions, couleurs, rayons, poses, opacites, strict=True
        ):
            if visite and pose <= 0 or not visite and pose >= 1:
                continue
            image, demi = _image_epingle(couleur, rayon, visite, ratio)
            painter.setOpacity(opacite * (pose if visite else 1.0))
            painter.drawPixmap(QPointF(x - demi, y - demi), image)

    painter.setOpacity(1.0)


# 2 -- Liaisons ----------------------------------------------------------------


def dessiner_liaisons_discretes(
    painter: QPainter, segments: np.ndarray, opacite: float, epaisseur: float
) -> None:
    """Dessine d'un seul coup les frontières entre pays non visités."""

    if not len(segments):
        return

    painter.setPen(
        QPen(_QColor_avec_alpha(QColor(ENCRE), round(60 * opacite)), epaisseur)
    )
    painter.drawLines([QLineF(*segment) for segment in segments.tolist()])


@lru_cache(maxsize=4096)
def _teintes_liaison(
    couleurs: tuple[str, str], poses: tuple[float, float], renforcee: bool
) -> tuple[list, list]:
    """Dégradés du fil et de son liseré clair, d'un pays à l'autre."""

    pose_1, pose_2 = poses
    double = min(poses) > 0
    trait, lisere = [], []

    for t in (0.0, 1.0) if double else (0.0, 0.3, 0.6, 1.0):
        if double:
            alpha = 235 * (pose_1 + (pose_2 - pose_1) * t)
        else:
            proche = 1 - t if pose_1 > 0 else t
            alpha = 40 + 175 * max(poses) * proche**1.6
        if renforcee:
            alpha = min(255, alpha + 45)

        couleur = melanger(couleurs[0], couleurs[1], t)
        trait.append((t, _QColor_avec_alpha(couleur, round(alpha))))
        lisere.append((t, _QColor_avec_alpha(QColor(PORCELAINE), round(alpha * 0.7))))

    return trait, lisere


def dessiner_liaison(
    painter: QPainter,
    segment: list[float],
    couleurs: tuple[str, str],
    poses: tuple[float, float],
    epaisseur: float,
    renforcee: bool = False,
) -> None:
    """Dessine un fil de couleur tendu entre deux pays.

    poses : épingle posée ou non à chaque bout. Vers un pays non visité, le fil
    s'efface progressivement.
    """

    ligne = QLineF(*segment)
    degrade = QLinearGradient(ligne.p1(), ligne.p2())
    trait, lisere = _teintes_liaison(couleurs, poses, renforcee)

    if min(poses) > 0 or renforcee:
        degrade.setStops(lisere)
        painter.setPen(QPen(QBrush(degrade), epaisseur * (2.9 if renforcee else 2.4)))
        painter.drawLine(ligne)

    degrade.setStops(trait)
    painter.setPen(QPen(QBrush(degrade), epaisseur * (1.5 if renforcee else 1.0)))
    painter.drawLine(ligne)


# 3 -- Noms des pays -----------------------------------------------------------


@lru_cache(maxsize=1024)
def image_nom(texte: str, visite: bool, ratio: float) -> QPixmap:
    """Nom d'un pays, cerné de clair pour rester lisible sur la carte."""

    police = QFont(police_marine())
    police.setPixelSize(12)
    police.setWeight(QFont.Weight.Bold if visite else QFont.Weight.Normal)

    taille = QFontMetricsF(police).size(0, texte)
    largeur, hauteur = taille.width() + 6, taille.height() + 4
    image = _image_vide(largeur, hauteur, ratio)
    cadre = QRectF(0, 0, largeur, hauteur)

    painter = QPainter(image)
    painter.setRenderHints(LISSAGE)
    painter.setFont(police)
    painter.setPen(QColor(252, 251, 247, 120))
    for dx in (-1.2, 0, 1.2):
        for dy in (-1.2, 0, 1.2):
            painter.drawText(
                cadre.translated(dx, dy), Qt.AlignmentFlag.AlignCenter, texte
            )
    painter.setPen(QColor(ENCRE if visite else ENCRE_DISCRETE))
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

        # Un pays visité peut masquer un simple repère, jamais une épingle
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
    """Dessine l'étiquette cartonnée d'un pays, au-dessus ou au-dessous de lui."""

    police = QFont(police_marine())
    police.setPixelSize(15)
    police.setWeight(QFont.Weight.Bold)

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
    painter.setBrush(QColor(16, 32, 52, 60))
    painter.drawRoundedRect(cadre.translated(0, 2).adjusted(-1, -1, 1, 1), 6, 6)
    painter.setBrush(
        degrade_vertical(
            cadre, (0.0, PORCELAINE), (0.6, PORCELAINE), (1.0, PORCELAINE_OMBRE)
        )
    )
    painter.setPen(QPen(QColor(couleur), 1.4))
    painter.drawRoundedRect(cadre, 5, 5)

    if reserve:
        haut_drapeau = cadre.center().y() - taille_drapeau.height() / 2
        painter.drawPixmap(QPointF(cadre.left() + marge, haut_drapeau), drapeau)

    painter.setFont(police)
    painter.setPen(QColor(ENCRE))
    painter.drawText(
        cadre.adjusted(marge + reserve, 0, -marge + 2, -1),
        Qt.AlignmentFlag.AlignVCenter
        | Qt.AlignmentFlag.AlignAbsolute
        | Qt.AlignmentFlag.AlignLeft,
        nom,
    )
