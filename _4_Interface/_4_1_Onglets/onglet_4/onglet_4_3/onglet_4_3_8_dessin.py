################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_3                                #
# Onglet 4.3.8 – Outils de dessin communs aux widgets de l'onglet              #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math
from functools import lru_cache

import numpy as np
from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QColor,
    QFont,
    QFontMetricsF,
    QImage,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QRadialGradient,
)

from _0_Utilitaires._0_3_fonctions_utiles_pyqt6 import (
    _QColor_avec_alpha,
    _trouver_police_disponible,
)
from _0_Utilitaires._0_23_journal import journal
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_11_rose_des_vents import (
    _dessiner_icone_rose_vents,
)

# Teintes des rivets : reflet, métal, ombre, contour
RIVET_ACIER = ("#E0E0D8", "#9A9D98", "#4C5050", "#303334")
RIVET_LAITON = ("#F0D58E", "#B0863F", "#624318", "#4B3215")

# Encre et papier (RGB) des affiches en sépia
SEPIA_ENCRE = (58, 34, 20)
SEPIA_PAPIER = (250, 235, 203)


# 1 -- Polices -----------------------------------------------------------------


@lru_cache(maxsize=None)
def police_titre() -> str:
    """Police à empattements des enseignes et des noms de pays."""
    return _trouver_police_disponible(
        [
            "CormorantGaramond",
            "Book Antiqua",
            "Georgia",
            "Palatino Linotype",
            "Times New Roman",
        ]
    )


@lru_cache(maxsize=None)
def police_technique() -> str:
    """Police sans empattements des tableaux d'affichage."""
    return _trouver_police_disponible(
        ["Century Gothic", "Segoe UI", "Quicksand", "Arial"]
    )


# 2 -- Texte adaptatif ---------------------------------------------------------


def ajuster_texte(
    painter: QPainter,
    texte: str,
    famille: str,
    largeur: float,
    taille_max: int,
    taille_min: int,
    graisse: QFont.Weight = QFont.Weight.DemiBold,
    espacement: float = 0.0,
) -> str:
    """Applique au painter la plus grande police faisant tenir le texte.

    ``espacement`` est l'espace entre les lettres, en proportion de la taille.
    Renvoie le texte à dessiner, tronqué si la taille minimale ne suffit pas.
    """

    for taille in range(taille_max, min(taille_min, taille_max) - 1, -1):

        police = QFont(famille, taille, graisse)
        police.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, taille * espacement)
        metrics = QFontMetricsF(police, painter.device())

        if metrics.horizontalAdvance(texte) <= largeur:
            break

    else:
        texte = metrics.elidedText(texte, Qt.TextElideMode.ElideRight, largeur)

    painter.setFont(police)
    return texte


# 3 -- Matières ----------------------------------------------------------------


def degrade(debut: QPointF, fin: QPointF, *etapes) -> QLinearGradient:
    """Crée un dégradé linéaire à partir de couples (position, couleur)."""
    resultat = QLinearGradient(debut, fin)
    for position, couleur in etapes:
        resultat.setColorAt(position, QColor(couleur))
    return resultat


def degrade_vertical(rect: QRectF, *etapes) -> QLinearGradient:
    """Crée un dégradé allant du haut au bas de ``rect``."""
    return degrade(rect.topLeft(), rect.bottomLeft(), *etapes)


def dessiner_ombre(
    painter: QPainter,
    rect: QRectF,
    rayon: float,
    diffusion: int = 5,
    decalage: float = 2.0,
    alpha: int = 70,
) -> None:
    """Dessine une ombre portée douce sous un rectangle arrondi.

    Remplace QGraphicsDropShadowEffect, qui oblige Qt à redessiner tout le
    widget dans une image intermédiaire à chaque rafraîchissement.
    """

    painter.save()
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(_QColor_avec_alpha(QColor("#000000"), round(alpha / diffusion)))

    for i in range(diffusion):
        painter.drawRoundedRect(
            rect.adjusted(-i, decalage - i, i, decalage + i), rayon + i, rayon + i
        )

    painter.restore()


def dessiner_reflet(
    painter: QPainter, rect: QRectF, rayon: float, alpha: int, hauteur: float = 0.32
) -> None:
    """Dessine le reflet clair du haut d'une plaque émaillée."""
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(
        degrade_vertical(
            rect,
            (0.0, QColor(255, 255, 255, alpha)),
            (hauteur, QColor(255, 255, 255, 0)),
            (1.0, QColor(255, 255, 255, 0)),
        )
    )
    painter.drawRoundedRect(rect, rayon, rayon)


def dessiner_rivet(
    painter: QPainter,
    centre: QPointF,
    rayon: float,
    teintes: tuple = RIVET_ACIER,
    fente: bool = False,
) -> None:
    """Dessine un rivet bombé, ou une vis si ``fente`` est vrai."""

    reflet, metal, ombre, contour = teintes

    relief = QRadialGradient(centre, rayon, centre - QPointF(rayon, rayon) * 0.3)
    relief.setColorAt(0.0, QColor(reflet))
    relief.setColorAt(0.45, QColor(metal))
    relief.setColorAt(1.0, QColor(ombre))

    painter.setPen(QPen(QColor(contour), max(0.4, rayon * 0.2)))
    painter.setBrush(relief)
    painter.drawEllipse(centre, rayon, rayon)

    if fente:
        demi_fente = QPointF(rayon * 0.5, 0)
        painter.drawLine(centre - demi_fente, centre + demi_fente)


# 4 -- Icônes des pays ---------------------------------------------------------


def convertir_en_sepia(image: QImage) -> QImage:
    """Renvoie une copie de l'image dans les tons d'une affiche ancienne."""

    source = image.convertToFormat(QImage.Format.Format_RGBA8888)
    octets = source.constBits()
    octets.setsize(source.sizeInBytes())
    pixels = np.frombuffer(octets, np.uint8).reshape(source.height(), -1, 4).copy()

    # Luminosité entre 0 et 1, légèrement contrastée
    clarte = pixels[..., :3] @ np.array([0.299, 0.587, 0.114]) / 255
    clarte = np.clip((clarte - 0.05) / 0.9, 0, 1)[..., None]

    encre, papier = np.array(SEPIA_ENCRE), np.array(SEPIA_PAPIER)
    pixels[..., :3] = encre * (1 - clarte) + papier * clarte

    # La copie finale rend l'image indépendante du tableau numpy.
    resultat = QImage(
        pixels.tobytes(),
        source.width(),
        source.height(),
        source.bytesPerLine(),
        QImage.Format.Format_RGBA8888,
    ).convertToFormat(QImage.Format.Format_ARGB32_Premultiplied)
    resultat.setDevicePixelRatio(image.devicePixelRatio())
    return resultat


@lru_cache(maxsize=96)
def image_icone_pays(
    fonction_icone, cote: int, echelle: float, sepia: bool = False
) -> QImage | None:
    """Rend une seule fois l'icône d'un pays, à la densité de l'écran.

    Les illustrations comptent des centaines de tracés : les redessiner à
    chaque rafraîchissement ralentirait le défilement. L'image est partagée par
    le cache et ne doit donc pas être modifiée. Renvoie None si le dessin
    échoue, l'appelant affichant alors l'emoji du pays.
    """

    pixels = max(1, round(cote * echelle))
    image = QImage(pixels, pixels, QImage.Format.Format_ARGB32_Premultiplied)
    image.setDevicePixelRatio(echelle)
    image.fill(Qt.GlobalColor.transparent)

    rendu = QPainter(image)
    rendu.setRenderHints(
        QPainter.RenderHint.Antialiasing | QPainter.RenderHint.SmoothPixmapTransform
    )
    try:
        fonction_icone(rendu, QPointF(cote / 2, cote / 2), cote * 0.98)
    except Exception:
        journal.exception("Icône de pays impossible à dessiner")
        return None
    finally:
        rendu.end()

    return convertir_en_sepia(image) if sepia else image


def _image_sans_illustration(emoji: str, cote: int, echelle: float) -> QImage:
    """Compose en sépia l'affiche d'un pays qui n'a pas encore d'illustration.

    Des rayons de soleil, à la manière des affiches anciennes, entourent
    l'emoji du pays ou, à défaut, une rose des vents.
    """

    pixels = max(1, round(cote * echelle))
    image = QImage(pixels, pixels, QImage.Format.Format_ARGB32_Premultiplied)
    image.setDevicePixelRatio(echelle)

    zone = QRectF(0, 0, cote, cote)
    centre = zone.center()

    rayons = QPainterPath()
    n_rayons = 14
    for i in range(n_rayons):
        angle = 2 * math.pi * i / n_rayons
        rayons.moveTo(centre)
        for a in (angle, angle + math.pi / n_rayons):
            rayons.lineTo(centre + QPointF(math.cos(a), math.sin(a)) * cote)
        rayons.closeSubpath()

    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.fillRect(zone, degrade_vertical(zone, (0.0, "#DDC9A0"), (1.0, "#C2A67C")))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(255, 250, 236, 150))
    painter.drawPath(rayons)
    painter.setBrush(QColor(255, 251, 240, 215))
    painter.drawEllipse(centre, cote * 0.37, cote * 0.37)

    if emoji:
        police = QFont()
        police.setPixelSize(max(8, round(cote * 0.48)))
        painter.setFont(police)
        painter.setPen(QColor("#2C2C2C"))
        painter.drawText(zone, Qt.AlignmentFlag.AlignCenter, emoji)
    else:
        _dessiner_icone_rose_vents(painter, centre, cote * 0.6)

    painter.end()
    return convertir_en_sepia(image)


def dessiner_affiche(
    painter: QPainter,
    rect: QRectF,
    image: QImage | None = None,
    emoji: str = "",
) -> None:
    """Dessine une affiche de voyage : cadre en laiton, papier et illustration."""

    cote = min(rect.width(), rect.height())
    epaisseur = max(2.0, cote * 0.035)

    # Cadre en laiton
    painter.setPen(QPen(QColor("#533819"), 0.8))
    painter.setBrush(
        degrade(
            rect.topLeft(),
            rect.bottomRight(),
            (0.0, "#D9B469"),
            (0.35, "#96702F"),
            (0.55, "#D0A450"),
            (1.0, "#6B4A1C"),
        )
    )
    painter.drawRoundedRect(rect, 2.5, 2.5)

    # Papier
    papier = rect.adjusted(epaisseur, epaisseur, -epaisseur, -epaisseur)
    painter.setPen(QPen(QColor("#5A4120"), 0.6))
    painter.setBrush(QColor("#FBF8F0"))
    painter.drawRect(papier)

    # Illustration, ou motif de remplacement pour les pays qui n'en ont pas
    zone = papier.adjusted(0.5, 0.5, -0.5, -0.5)
    if image is None:
        image = _image_sans_illustration(
            emoji, round(zone.width()), painter.device().devicePixelRatioF()
        )
    painter.drawImage(zone, image)
