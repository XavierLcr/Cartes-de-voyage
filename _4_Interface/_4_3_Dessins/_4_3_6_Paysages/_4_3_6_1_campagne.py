################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_6_Paysages                                    #
# 4.3.6.1 – Classe de création d'un paysage de campagne                        #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import math
import random
import time

from functools import lru_cache
from typing import Callable, NamedTuple

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QBrush,
    QColor,
    QImage,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPolygonF,
    QRadialGradient,
)


# 1 -- Fonctions utilitaires ---------------------------------------------------


## 1.1 -- Couleurs -------------------------------------------------------------


def _qcolor(couleur: QColor | str) -> QColor:
    """Retourne un QColor."""
    return couleur if isinstance(couleur, QColor) else QColor(couleur)


def _avec_alpha(couleur: QColor | str, alpha: int) -> QColor:
    """Retourne une copie de la couleur avec l'alpha demandé."""
    couleur = QColor(_qcolor(couleur))
    couleur.setAlpha(max(0, min(255, alpha)))
    return couleur


def _melanger(
    couleur_1: QColor | str, couleur_2: QColor | str, proportion: float
) -> QColor:
    """Interpole deux couleurs en RGB."""
    r1, v1, b1, a1 = _qcolor(couleur_1).getRgb()
    r2, v2, b2, a2 = _qcolor(couleur_2).getRgb()
    p = max(0.0, min(1.0, proportion))

    return QColor(
        round(r1 + (r2 - r1) * p),
        round(v1 + (v2 - v1) * p),
        round(b1 + (b2 - b1) * p),
        round(a1 + (a2 - a1) * p),
    )


def _eclaircir(couleur: QColor | str, proportion: float = 0.20) -> QColor:
    """Éclaircit une couleur."""
    return _melanger(couleur, "#FFFFFF", proportion)


def _assombrir(couleur: QColor | str, proportion: float = 0.20) -> QColor:
    """Assombrit une couleur."""
    return _melanger(couleur, "#000000", proportion)


@lru_cache(maxsize=512)
def _nuancier(rgba_1: int, rgba_2: int, n: int = 5) -> tuple[QBrush, ...]:
    """Pinceaux répartis entre deux couleurs, gardés d'une touche à l'autre."""
    c1, c2 = QColor.fromRgba(rgba_1), QColor.fromRgba(rgba_2)
    return tuple(QBrush(_melanger(c1, c2, i / (n - 1))) for i in range(n))


## 1.2 -- Bandes défilantes ----------------------------------------------------


class _Bande(NamedTuple):
    """Plan du décor, peint une seule fois et qui se répète sans raccord."""

    image: QImage
    y: float
    periode: float
    vitesse: float  # part de la distance du train
    derive: float  # déplacement propre, en pixels par seconde


def _creer_bande(
    dessin: Callable[[QPainter, float], None],
    periode: float,
    y_haut: float,
    y_bas: float,
    ratio: float,
    vitesse: float,
    derive: float = 0.0,
) -> _Bande:
    """
    Peint un plan sur une image transparente.

    `dessin` reçoit le painter, en coordonnées de scène, et la période exacte
    de la bande : un nombre entier de pixels, pour un raccord invisible.
    """
    largeur = max(1, round(periode * ratio))
    haut = math.floor(y_haut * ratio)
    image = QImage(
        largeur,
        max(1, math.ceil(y_bas * ratio) - haut),
        QImage.Format.Format_ARGB32_Premultiplied,
    )
    image.setDevicePixelRatio(ratio)
    image.fill(0)

    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.translate(0.0, -haut / ratio)
    dessin(painter, largeur / ratio)
    painter.end()

    return _Bande(image, haut / ratio, largeur / ratio, vitesse, derive)


def _decalage(bande: _Bande, distance: float, temps: float) -> float:
    """Position de la bande, arrondie au pixel de l'écran."""
    ratio = bande.image.devicePixelRatio()
    decalage = (distance * bande.vitesse + temps * bande.derive) % bande.periode
    return -round(decalage * ratio) / ratio


def _poser_image(painter: QPainter, image: QImage, x: float, y: float) -> None:
    """
    Pose une image pixel pour pixel.

    Annuler l'échelle de l'écran évite à Qt un redimensionnement inutile, deux
    fois plus lent.
    """
    ratio = image.devicePixelRatio()
    painter.save()
    painter.scale(1 / ratio, 1 / ratio)
    painter.drawImage(
        QRectF(x * ratio, y * ratio, image.width(), image.height()), image
    )
    painter.restore()


def _poser_bande(
    painter: QPainter, bande: _Bande, largeur: float, distance: float, temps: float
) -> None:
    """Affiche une bande autant de fois que nécessaire."""
    x = _decalage(bande, distance, temps)

    while x < largeur:
        _poser_image(painter, bande.image, x, bande.y)
        x += bande.periode


def _repetitions(x: float, marge: float, periode: float) -> list[float]:
    """Abscisses où peindre un élément pour qu'il traverse le raccord."""
    return [
        x + k * periode
        for k in (-1, 0, 1)
        if -marge < x + k * periode < periode + marge
    ]


def _creer_vignettes(
    painter: QPainter,
    n: int,
    largeur: float,
    hauteur: float,
    dessin: Callable[[QPainter, int], None],
) -> list[QImage]:
    """
    Peint `n` modèles à poser ensuite plusieurs fois sur une bande.

    `dessin` reçoit le painter et le numéro du modèle, dont le pied est à
    l'origine. C'est bien plus rapide que de redessiner chaque buisson.
    """
    ratio = painter.device().devicePixelRatioF()
    vignettes = []

    for i in range(n):
        image = QImage(
            math.ceil(largeur * ratio),
            math.ceil(hauteur * ratio),
            QImage.Format.Format_ARGB32_Premultiplied,
        )
        image.setDevicePixelRatio(ratio)
        image.fill(0)

        interne = QPainter(image)
        interne.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        interne.setPen(Qt.PenStyle.NoPen)
        interne.translate(largeur / 2, hauteur * 0.90)
        dessin(interne, i)
        interne.end()
        vignettes.append(image)

    return vignettes


def _poser_vignette(
    painter: QPainter, vignette: QImage, x: float, y: float, periode: float
) -> None:
    """Pose un modèle, pied en (x, y), des deux côtés du raccord au besoin."""
    ratio = vignette.devicePixelRatio()
    largeur, hauteur = vignette.width() / ratio, vignette.height() / ratio

    for xr in _repetitions(x, largeur / 2, periode):
        painter.drawImage(
            QPointF(
                round((xr - largeur / 2) * ratio) / ratio,
                round((y - hauteur * 0.90) * ratio) / ratio,
            ),
            vignette,
        )


def _profil(
    rng: random.Random, periode: float, ondes: tuple[tuple[float, float], ...]
) -> Callable[[float], float]:
    """
    Crée un relief périodique compris entre -1 et 1.

    `ondes` contient des couples (longueur d'onde, amplitude).
    """
    termes = [
        (max(1, round(periode / longueur)), amplitude, rng.uniform(0.0, math.tau))
        for longueur, amplitude in ondes
    ]
    total = sum(amplitude for _, amplitude, _ in termes)

    return lambda x: (
        sum(a * math.sin(math.tau * n * x / periode + phi) for n, a, phi in termes)
        / total
    )


def _chemin_relief(
    relief: Callable[[float], float], periode: float, y_bas: float, pas: float
) -> QPainterPath:
    """Ferme un relief vers le bas pour pouvoir le remplir."""
    n = max(2, math.ceil(periode / pas))
    points = [
        QPointF(periode * i / n, relief(periode * i / n)) for i in range(-1, n + 2)
    ]
    points += [QPointF(points[-1].x(), y_bas), QPointF(points[0].x(), y_bas)]

    chemin = QPainterPath()
    chemin.addPolygon(QPolygonF(points))
    chemin.closeSubpath()
    return chemin


def _degrade_vertical(y_haut: float, y_bas: float, *couleurs) -> QBrush:
    """Dégradé vertical dont les couleurs sont également réparties."""
    degrade = QLinearGradient(0.0, y_haut, 0.0, y_bas)

    for i, couleur in enumerate(couleurs):
        degrade.setColorAt(i / max(1, len(couleurs) - 1), _qcolor(couleur))

    return QBrush(degrade)


# 2 -- Éléments du décor -------------------------------------------------------


## 2.1 -- Nuages et végétation -------------------------------------------------


def _dessiner_nuage(
    painter: QPainter, rng: random.Random, x: float, y: float, largeur: float
) -> None:
    """Cumulus à base plate, blanc en haut et bleuté en bas."""
    n = rng.randint(7, 9)
    sommet = rng.uniform(0.30, 0.70)
    contour = QPainterPath()
    contour.setFillRule(Qt.FillRule.WindingFill)
    lobes = []

    for i in range(n):
        t = i / (n - 1)
        bosse = 1 - abs(t - sommet) / max(sommet, 1 - sommet)
        rayon = largeur * (0.045 + 0.115 * bosse**0.8 * rng.uniform(0.65, 1.20))
        centre = QPointF(
            x + (t - 0.5) * largeur * 0.86,
            y - rayon * rng.uniform(0.55, 0.80) - largeur * 0.05 * bosse,
        )
        lobes.append((centre, rayon))
        contour.addEllipse(centre, rayon, rayon)

    contour.addRoundedRect(
        QRectF(x - largeur * 0.43, y - largeur * 0.07, largeur * 0.86, largeur * 0.07),
        largeur * 0.035,
        largeur * 0.035,
    )

    painter.save()
    decoupe = QPainterPath()
    decoupe.addRect(QRectF(x - largeur, y - largeur, 2 * largeur, largeur))
    contour = contour.simplified().intersected(decoupe)
    painter.fillPath(
        contour,
        _degrade_vertical(y - largeur * 0.30, y, "#FFFFFF", "#F7FAFB", "#C9DAE6"),
    )

    painter.setClipPath(contour)
    for centre, rayon in lobes:
        halo = QRadialGradient(
            centre - QPointF(rayon * 0.35, rayon * 0.40), rayon * 1.1
        )
        halo.setColorAt(0.0, QColor(255, 255, 255, 210))
        halo.setColorAt(0.6, QColor(255, 255, 255, 70))
        halo.setColorAt(1.0, QColor(255, 255, 255, 0))
        painter.setBrush(QBrush(halo))
        painter.drawEllipse(centre, rayon, rayon)
    painter.restore()


def _dessiner_feuillage(
    painter: QPainter,
    rng: random.Random,
    x: float,
    y: float,
    rx: float,
    ry: float,
    couleur: QColor,
    details: int,
) -> None:
    """
    Masse de feuilles éclairée par la gauche.

    Le feuillage est monté en touches de plus en plus petites et claires,
    de l'ombre vers la lumière.
    """
    passes = (
        # part des touches, taille, étendue, décalage, teinte
        (0.35, 0.40, 0.68, 0.04, _assombrir(couleur, 0.30)),
        (0.90, 0.19, 0.82, -0.05, couleur),
        (0.95, 0.12, 0.72, -0.18, _melanger(couleur, "#D8DF7E", 0.24)),
        (0.85, 0.065, 0.66, -0.27, _melanger(couleur, "#EEF0A0", 0.42)),
    )

    grain = math.sqrt(rx * ry)
    painter.setBrush(_assombrir(couleur, 0.24))
    painter.drawEllipse(QPointF(x, y), rx * 0.80, ry * 0.76)

    for part, taille, etendue, decalage, teinte in passes:
        nuances = _nuancier(teinte.rgba(), _melanger(teinte, couleur, 0.35).rgba())

        for _ in range(max(4, round(details * part))):
            angle = math.tau * rng.random()
            rayon = math.sqrt(rng.random()) * etendue
            r = taille * (0.75 + 0.50 * rng.random())
            painter.setBrush(nuances[int(5 * rng.random())])
            painter.drawEllipse(
                QPointF(
                    x + rx * (math.cos(angle) * rayon + decalage),
                    y + ry * (math.sin(angle) * rayon + decalage),
                ),
                grain * r,
                grain * r * 0.88,
            )


def _dessiner_arbre(
    painter: QPainter,
    rng: random.Random,
    x: float,
    y: float,
    taille: float,
    couleur: QColor,
    couleur_tronc: QColor,
    details: int = 34,
) -> None:
    """Grand arbre à la couronne ample, avec son ombre au sol."""
    painter.setBrush(QColor(40, 60, 30, 55))
    painter.drawEllipse(QPointF(x + taille * 0.10, y), taille * 0.36, taille * 0.035)

    # Tronc évasé et deux départs de branches
    largeur = taille * 0.042
    y_fourche = y - taille * 0.40
    tronc = QPainterPath(QPointF(x - largeur * 1.6, y))
    tronc.quadTo(
        QPointF(x - largeur * 0.7, y - taille * 0.06),
        QPointF(x - largeur * 0.7, y_fourche),
    )
    tronc.lineTo(x + largeur * 0.7, y_fourche)
    tronc.quadTo(
        QPointF(x + largeur * 0.7, y - taille * 0.06), QPointF(x + largeur * 1.7, y)
    )
    tronc.closeSubpath()
    degrade = QLinearGradient(x - largeur, 0.0, x + largeur, 0.0)
    degrade.setColorAt(0.0, _eclaircir(couleur_tronc, 0.18))
    degrade.setColorAt(1.0, _assombrir(couleur_tronc, 0.35))
    painter.fillPath(tronc, QBrush(degrade))

    painter.setPen(
        QPen(
            _assombrir(couleur_tronc, 0.15),
            largeur * 0.8,
            Qt.PenStyle.SolidLine,
            Qt.PenCapStyle.RoundCap,
        )
    )
    for sens in (-1, 1):
        painter.drawLine(
            QPointF(x, y - taille * 0.30),
            QPointF(x + sens * taille * 0.15, y - taille * 0.48),
        )
    painter.setPen(Qt.PenStyle.NoPen)

    # Couronne : deux masses latérales derrière la masse centrale
    for dx, dy, echelle in ((-0.18, 0.50, 0.62), (0.19, 0.52, 0.60), (0.0, 0.66, 1.0)):
        _dessiner_feuillage(
            painter,
            rng,
            x + dx * taille,
            y - dy * taille,
            taille * 0.32 * echelle,
            taille * 0.32 * echelle,
            couleur,
            round(details * echelle),
        )


def _dessiner_peuplier(
    painter: QPainter,
    rng: random.Random,
    x: float,
    y: float,
    taille: float,
    couleur: QColor,
    couleur_tronc: QColor,
) -> None:
    """Peuplier élancé."""
    painter.setBrush(couleur_tronc)
    painter.drawRect(
        QRectF(x - taille * 0.012, y - taille * 0.2, taille * 0.024, taille * 0.2)
    )

    for i in range(26):
        t = i / 25
        demi = taille * 0.095 * math.sin(math.pi * min(1.0, 0.18 + 0.80 * t)) ** 0.7
        teinte = _melanger(_assombrir(couleur, 0.20), couleur, rng.random())
        painter.setBrush(teinte)
        painter.drawEllipse(
            QPointF(x + rng.uniform(-0.2, 0.2) * demi, y - taille * (0.12 + 0.82 * t)),
            demi,
            taille * 0.06,
        )
        painter.setBrush(_melanger(couleur, "#E6EA92", rng.uniform(0.15, 0.40)))
        painter.drawEllipse(
            QPointF(x - 0.45 * demi, y - taille * (0.12 + 0.82 * t) - taille * 0.01),
            demi * 0.40,
            taille * 0.022,
        )


## 2.2 -- Bâtiments ------------------------------------------------------------


def _dessiner_maison(
    painter: QPainter,
    rng: random.Random,
    x: float,
    y: float,
    taille: float,
    couleur_toit: QColor,
) -> None:
    """Petite maison de village vue de trois quarts."""
    mur = _melanger("#F4E8D0", "#E7D3B1", rng.random())
    largeur = taille * rng.uniform(1.0, 1.5)
    hauteur = taille * rng.uniform(0.50, 0.68)
    pignon = taille * 0.50
    faite = taille * 0.42

    # Façade éclairée, puis pignon dans l'ombre
    painter.setBrush(mur)
    painter.drawRect(QRectF(x, y - hauteur, largeur, hauteur))
    painter.setBrush(_assombrir(mur, 0.16))
    painter.drawPolygon(
        QPolygonF(
            [
                QPointF(x + largeur, y),
                QPointF(x + largeur, y - hauteur),
                QPointF(x + largeur + pignon / 2, y - hauteur - faite),
                QPointF(x + largeur + pignon, y - hauteur),
                QPointF(x + largeur + pignon, y),
            ]
        )
    )

    # Toit et cheminée
    painter.setBrush(_assombrir(couleur_toit, 0.25))
    painter.drawRect(
        QRectF(
            x + largeur * 0.25, y - hauteur - faite * 1.35, taille * 0.12, faite * 0.7
        )
    )
    painter.setBrush(
        _degrade_vertical(
            y - hauteur - faite,
            y - hauteur,
            _eclaircir(couleur_toit, 0.16),
            _assombrir(couleur_toit, 0.08),
        )
    )
    painter.drawPolygon(
        QPolygonF(
            [
                QPointF(x - taille * 0.07, y - hauteur + taille * 0.04),
                QPointF(x + pignon * 0.42, y - hauteur - faite),
                QPointF(x + largeur + pignon / 2, y - hauteur - faite),
                QPointF(x + largeur + taille * 0.02, y - hauteur + taille * 0.04),
            ]
        )
    )

    # Fenêtres
    painter.setBrush(QColor("#5E7480"))
    n = max(2, round(largeur / (taille * 0.42)))
    for i in range(n):
        painter.drawRect(
            QRectF(
                x + largeur * (i + 0.5) / n - taille * 0.06,
                y - hauteur * 0.72,
                taille * 0.12,
                hauteur * 0.34,
            )
        )


def _dessiner_eglise(painter: QPainter, x: float, y: float, taille: float) -> None:
    """Église de village et son clocher d'ardoise."""
    pierre, ardoise = QColor("#EADCC0"), QColor("#5F6E7E")

    # Nef
    painter.setBrush(_assombrir(pierre, 0.07))
    painter.drawRect(QRectF(x, y - taille * 0.55, taille * 1.05, taille * 0.55))
    painter.setBrush(ardoise)
    painter.drawPolygon(
        QPolygonF(
            [
                QPointF(x - taille * 0.05, y - taille * 0.53),
                QPointF(x + taille * 0.05, y - taille * 0.90),
                QPointF(x + taille * 1.00, y - taille * 0.90),
                QPointF(x + taille * 1.12, y - taille * 0.53),
            ]
        )
    )
    painter.setBrush(QColor("#6B7C88"))
    for i in range(3):
        painter.drawRoundedRect(
            QRectF(
                x + taille * (0.28 + 0.26 * i),
                y - taille * 0.42,
                taille * 0.09,
                taille * 0.28,
            ),
            taille * 0.045,
            taille * 0.045,
        )

    # Clocher
    degrade = QLinearGradient(x - taille * 0.26, 0.0, x + taille * 0.10, 0.0)
    degrade.setColorAt(0.0, _eclaircir(pierre, 0.25))
    degrade.setColorAt(1.0, _assombrir(pierre, 0.16))
    painter.setBrush(QBrush(degrade))
    painter.drawRect(
        QRectF(x - taille * 0.26, y - taille * 1.15, taille * 0.36, taille * 1.15)
    )
    painter.setBrush(QColor("#5A6870"))
    painter.drawRoundedRect(
        QRectF(x - taille * 0.14, y - taille * 1.05, taille * 0.12, taille * 0.22),
        taille * 0.06,
        taille * 0.06,
    )
    for bord, teinte in (
        (-0.31, _eclaircir(ardoise, 0.18)),
        (0.15, _assombrir(ardoise, 0.12)),
    ):
        painter.setBrush(teinte)
        painter.drawPolygon(
            QPolygonF(
                [
                    QPointF(x + bord * taille, y - taille * 1.13),
                    QPointF(x - taille * 0.08, y - taille * 2.0),
                    QPointF(x - taille * 0.05, y - taille * 1.13),
                ]
            )
        )


def _dessiner_moulin(painter: QPainter, x: float, y: float, taille: float) -> None:
    """Tour d'un moulin à vent ; ses ailes tournent, elles sont peintes à part."""
    degrade = QLinearGradient(x - taille * 0.16, 0.0, x + taille * 0.16, 0.0)
    degrade.setColorAt(0.0, QColor("#F6EBD5"))
    degrade.setColorAt(1.0, QColor("#C4AF8C"))
    painter.setBrush(QBrush(degrade))
    painter.drawPolygon(
        QPolygonF(
            [
                QPointF(x - taille * 0.17, y),
                QPointF(x - taille * 0.12, y - taille * 0.58),
                QPointF(x + taille * 0.12, y - taille * 0.58),
                QPointF(x + taille * 0.17, y),
            ]
        )
    )
    painter.setBrush(QColor("#6A5244"))
    painter.drawRoundedRect(
        QRectF(x - taille * 0.05, y - taille * 0.17, taille * 0.10, taille * 0.17),
        taille * 0.05,
        taille * 0.05,
    )
    painter.setBrush(QColor("#74594A"))
    painter.drawPolygon(
        QPolygonF(
            [
                QPointF(x - taille * 0.16, y - taille * 0.56),
                QPointF(x, y - taille * 0.84),
                QPointF(x + taille * 0.16, y - taille * 0.56),
            ]
        )
    )


def _dessiner_ailes(
    painter: QPainter, x: float, y: float, taille: float, angle: float
) -> None:
    """Ailes du moulin, tournées de `angle` degrés."""
    painter.save()
    painter.translate(x, y - taille * 0.62)
    painter.rotate(angle)

    for _ in range(4):
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(250, 243, 226, 235))
        painter.drawRect(QRectF(0.0, -taille * 0.50, taille * 0.09, taille * 0.40))
        painter.setPen(QPen(QColor("#6A5244"), max(0.8, taille * 0.018)))
        painter.drawLine(QPointF(0.0, 0.0), QPointF(0.0, -taille * 0.52))
        painter.rotate(90)

    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor("#4F3D33"))
    painter.drawEllipse(QPointF(0.0, 0.0), taille * 0.03, taille * 0.03)
    painter.restore()


## 2.3 -- Vie des champs -------------------------------------------------------


def _dessiner_botte(painter: QPainter, x: float, y: float, taille: float) -> None:
    """Botte de foin ronde."""
    painter.setBrush(QColor(90, 75, 30, 60))
    painter.drawEllipse(QPointF(x + taille * 0.45, y), taille * 0.95, taille * 0.13)
    painter.setBrush(_degrade_vertical(y - taille, y, "#EFD588", "#D3AE57", "#A27F3A"))
    painter.drawRoundedRect(
        QRectF(x, y - taille, taille * 1.05, taille), taille * 0.30, taille * 0.45
    )
    painter.setBrush(QColor("#EBCF80"))
    painter.drawEllipse(QPointF(x, y - taille / 2), taille * 0.34, taille / 2)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(QPen(QColor("#B8954A"), max(0.6, taille * 0.05)))
    for r in (0.30, 0.62):
        painter.drawEllipse(
            QPointF(x, y - taille / 2), taille * 0.34 * r, taille / 2 * r
        )
    painter.setPen(Qt.PenStyle.NoPen)


def _dessiner_vache(
    painter: QPainter, rng: random.Random, x: float, y: float, taille: float
) -> None:
    """Vache dans son pré, debout ou en train de brouter."""
    robe = QColor(rng.choice(("#FBF6EC", "#FBF6EC", "#A8673C")))
    tache = QColor("#7A4A30") if robe.lightness() > 200 else QColor("#F6E9D6")
    broute = rng.random() < 0.6

    painter.save()
    painter.translate(x, y)
    painter.scale(taille * rng.choice((-1, 1)), taille)

    painter.setBrush(QColor(40, 60, 30, 60))
    painter.drawEllipse(QPointF(0.0, 0.0), 0.62, 0.05)
    painter.setBrush(_assombrir(robe, 0.18))
    for px in (-0.38, -0.26, 0.24, 0.35):
        painter.drawRect(QRectF(px, -0.34, 0.075, 0.34))

    corps = QPainterPath(QPointF(-0.46, -0.70))
    corps.quadTo(QPointF(0.0, -0.64), QPointF(0.44, -0.72))
    corps.quadTo(QPointF(0.52, -0.45), QPointF(0.40, -0.30))
    corps.quadTo(QPointF(0.0, -0.20), QPointF(-0.42, -0.30))
    corps.quadTo(QPointF(-0.52, -0.50), QPointF(-0.46, -0.70))
    painter.fillPath(corps, robe)

    painter.save()
    painter.setClipPath(corps)
    painter.setBrush(tache)
    painter.drawEllipse(QPointF(-0.22, -0.60), 0.17, 0.15)
    painter.drawEllipse(QPointF(0.20, -0.45), 0.15, 0.13)
    painter.restore()

    # Encolure et tête
    xt, yt = (0.68, -0.16) if broute else (0.66, -0.80)
    painter.setPen(QPen(robe, 0.22, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
    painter.drawLine(QPointF(0.38, -0.58), QPointF(xt - 0.06, yt + 0.02))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(tache)
    painter.drawEllipse(QPointF(xt, yt), 0.13, 0.10)
    painter.setBrush(QColor("#E6B9A2"))
    painter.drawEllipse(QPointF(xt + 0.11, yt + 0.03), 0.055, 0.06)
    painter.restore()


# 3 -- Classe de paysage -------------------------------------------------------


class PaysageCampagne:
    """
    Dessine un paysage de campagne destiné à défiler derrière le train.

    Le décor est composé de plusieurs profondeurs :

        - ciel et nuages ;
        - collines lointaines bleutées ;
        - coteau découpé en champs par ses haies, avec son moulin ;
        - village, bottes de foin et peupliers ;
        - pré, vaches, grands arbres et poteaux télégraphiques optionnels ;
        - talus fleuri de la voie.

    Chaque plan se déplace à sa propre vitesse afin de créer un effet de
    parallaxe. Il est peint une seule fois, sur une bande qui se répète sans
    raccord : l'afficher pendant le défilement ne coûte presque rien.

    `distance` correspond à la distance visuelle parcourue par le train.
    """

    def __init__(
        self,
        graine: int = 24,
        couleur_ciel_haut: QColor | str = "#7FBCE2",
        couleur_ciel_bas: QColor | str = "#F7F0DC",
        couleur_colline_loin: QColor | str = "#8FB4CB",
        couleur_colline_proche: QColor | str = "#86A877",
        couleur_champ_1: QColor | str = "#E4C566",
        couleur_champ_2: QColor | str = "#9CBB5E",
        couleur_haie: QColor | str = "#4F7743",
        couleur_tronc: QColor | str = "#76563D",
        couleur_feuillage: QColor | str = "#5C8A41",
        couleur_poteau: QColor | str = "#5C5144",
        poteaux: bool = True,
    ):
        self.graine = graine

        self.couleur_ciel_haut = _qcolor(couleur_ciel_haut)
        self.couleur_ciel_bas = _qcolor(couleur_ciel_bas)
        self.couleur_colline_loin = _qcolor(couleur_colline_loin)
        self.couleur_colline_proche = _qcolor(couleur_colline_proche)
        self.couleur_champ_1 = _qcolor(couleur_champ_1)
        self.couleur_champ_2 = _qcolor(couleur_champ_2)
        self.couleur_haie = _qcolor(couleur_haie)
        self.couleur_tronc = _qcolor(couleur_tronc)
        self.couleur_feuillage = _qcolor(couleur_feuillage)
        self.couleur_poteau = _qcolor(couleur_poteau)

        self.poteaux = poteaux

        self._horloge = time.monotonic()
        self._cle = None
        self._ciel = None
        self._plans = []
        self._bandes = []
        self._moulin = None

    # --------------------------------------------------------------------------
    # Préparation des plans
    # --------------------------------------------------------------------------

    def preparer(self, rect_scene: QRectF, y_rail: float, ratio: float) -> bool:
        """
        Peint un des plans qui manquent pour cette taille de scène.

        Renvoie True quand tout est prêt. Appelée tant que le paysage est encore
        caché, cette méthode évite de tout peindre d'un coup à son apparition.

        `ratio` est le nombre de pixels de l'écran par pixel logique.
        """
        cle = (
            rect_scene.width(),
            rect_scene.height(),
            y_rail - rect_scene.top(),
            ratio,
        )
        if self._cle != cle:
            self._initialiser_plans(*cle)

        if len(self._bandes) < len(self._plans):
            self._bandes.append(self._plans[len(self._bandes)]())

        return len(self._bandes) == len(self._plans)

    def liberer(self) -> None:
        """Rend la mémoire des bandes ; elles seront repeintes au besoin."""
        self._cle = None
        self._ciel = None
        self._plans = []
        self._bandes = []

    def _initialiser_plans(
        self, w: float, h: float, y_rail: float, ratio: float
    ) -> None:
        """Peint le ciel et dresse la liste des plans à peindre."""
        self._cle = (w, h, y_rail, ratio)
        self._bandes = []
        self._ciel = self._creer_ciel(w, h, y_rail, ratio)

        def bande(dessin, etendue, y_haut, y_bas, vitesse, derive=0.0):
            rng = random.Random(f"{self.graine}-{dessin.__name__}")
            return lambda: _creer_bande(
                lambda p, periode: dessin(p, rng, periode, h, y_rail),
                max(w * 1.10, w * 0.40 + h * etendue),
                y_haut,
                y_bas,
                ratio,
                vitesse,
                derive,
            )

        r = y_rail
        self._plans = [
            bande(self._peindre_nuages, 1.8, 0.0, r * 0.50, 0.007, 1.6),
            bande(self._peindre_collines, 1.8, r * 0.30, r * 0.80, 0.017),
            bande(self._peindre_coteau, 2.2, r * 0.25, r * 0.90, 0.042),
            bande(self._peindre_village, 2.6, r * 0.38, r, 0.085),
            bande(self._peindre_pre, 3.0, r * 0.36, r + 2, 0.19),
            bande(self._peindre_talus, 2.4, r - h * 0.06, h, 1.0),
        ]

    def _creer_ciel(self, w: float, h: float, y_rail: float, ratio: float) -> QImage:
        """Peint le ciel, immobile."""
        image = QImage(
            math.ceil(w * ratio), math.ceil(h * ratio), QImage.Format.Format_RGB32
        )
        image.setDevicePixelRatio(ratio)

        painter = QPainter(image)
        painter.fillRect(
            QRectF(0.0, 0.0, w + 1, h + 1),
            _degrade_vertical(
                0.0,
                y_rail * 0.70,
                self.couleur_ciel_haut,
                _melanger(self.couleur_ciel_haut, "#EAF4F6", 0.60),
                self.couleur_ciel_bas,
            ),
        )

        # Lumière du soleil, hors champ en haut à gauche
        lueur = QRadialGradient(QPointF(w * 0.12, 0.0), h * 0.95)
        lueur.setColorAt(0.0, QColor(255, 255, 250, 150))
        lueur.setColorAt(0.5, QColor(255, 255, 250, 45))
        lueur.setColorAt(1.0, QColor(255, 255, 250, 0))
        painter.fillRect(QRectF(0.0, 0.0, w + 1, h + 1), QBrush(lueur))
        painter.end()
        return image

    # --------------------------------------------------------------------------
    # Lointain
    # --------------------------------------------------------------------------

    def _peindre_nuages(self, painter, rng, periode, h, y_rail) -> None:
        """Quelques cumulus, plus petits près de l'horizon."""
        n = max(4, round(periode / (h * 0.48)))

        for i in range(n):
            x = periode * (i + rng.uniform(0.15, 0.85)) / n
            t = (i * 0.618 + rng.uniform(0.0, 0.25)) % 1.0
            largeur = h * (0.46 - 0.30 * t) * rng.uniform(0.85, 1.15)
            graine = rng.random()
            for xr in _repetitions(x, largeur, periode):
                _dessiner_nuage(
                    painter, random.Random(graine), xr, h * (0.13 + 0.17 * t), largeur
                )

    def _peindre_collines(self, painter, rng, periode, h, y_rail) -> None:
        """Deux lignes de collines voilées par l'air."""
        for y, amplitude, couleur, brume in (
            (0.485, 0.050, self.couleur_colline_loin, 0.26),
            (0.555, 0.045, self.couleur_colline_proche, 0.30),
        ):
            onde = _profil(
                rng, periode, ((h * 1.1, 1.0), (h * 0.47, 0.45), (h * 0.21, 0.16))
            )
            relief = lambda x: y_rail * (y - amplitude * onde(x))
            teinte = _melanger(couleur, self.couleur_ciel_bas, brume)

            # Lisière boisée sur la crête
            painter.setBrush(_melanger(teinte, "#5B7F78", 0.24))
            x = 0.0
            while x < periode:
                r = h * rng.uniform(0.004, 0.010)
                if onde(x * 1.0 + h * 0.2) > -0.15:
                    for xr in _repetitions(x, r * 2, periode):
                        painter.drawEllipse(QPointF(xr, relief(x)), r * 1.3, r)
                x += r * 1.5

            painter.fillPath(
                _chemin_relief(relief, periode, y_rail * 0.80, h * 0.02),
                _degrade_vertical(
                    y_rail * (y - amplitude),
                    y_rail * (y + 0.12),
                    teinte,
                    _melanger(teinte, self.couleur_ciel_bas, 0.45),
                ),
            )

    # --------------------------------------------------------------------------
    # Champs
    # --------------------------------------------------------------------------

    def _peindre_parcelles(
        self,
        painter: QPainter,
        rng: random.Random,
        periode: float,
        relief: Callable[[float], float],
        y_bas: float,
        rangs: tuple[float, ...],
        largeur: float,
        brume: float,
        haie: float,
    ) -> None:
        """
        Découpe un versant en champs séparés par des haies.

        `rangs` donne la profondeur des limites, de 0 (crête) à 1 (bas) ;
        les champs s'élargissent en se rapprochant.
        """
        couleurs = (
            self.couleur_champ_1,
            self.couleur_champ_2,
            _melanger(self.couleur_champ_2, "#6E9A4A", 0.60),
            _melanger(self.couleur_champ_1, "#F0E08A", 0.55),
            _melanger(self.couleur_champ_2, "#D3DB8C", 0.55),
            QColor("#C39A68"),
        )

        def y(x: float, v: float) -> float:
            crete = relief(x)
            return crete + (y_bas - crete) * v

        limites = []
        precedente = None

        for v0, v1 in zip(rangs, rangs[1:]):
            n = max(3, round(periode / (largeur * (0.55 + 1.1 * v1))))
            pas = periode / n
            bords = [(i + rng.uniform(-0.24, 0.24)) * pas for i in range(n)]
            fuites = [
                rng.choice((-1, 1)) * rng.uniform(0.16, 0.55) * pas for _ in range(n)
            ]
            bords.append(bords[0] + periode)
            fuites.append(fuites[0])

            for i in range(n):
                couleur = rng.choice([c for c in couleurs if c is not precedente])
                precedente = couleur
                teinte = _melanger(
                    couleur, self.couleur_ciel_bas, brume * (1 - 0.6 * v1)
                )
                g, d = bords[i], bords[i + 1]
                fg, fd = fuites[i], fuites[i + 1]
                n_sillons = rng.choice((0, 7, 11, 15))

                for dx in (-periode, 0.0, periode):
                    if d + dx + pas < 0 or g + dx - pas > periode:
                        continue

                    haut = [g + (d - g) * k / 12 + dx for k in range(13)]
                    bas = [g + fg + (d + fd - g - fg) * k / 12 + dx for k in range(13)]
                    champ = QPolygonF(
                        [QPointF(x, y(x, v0)) for x in haut]
                        + [QPointF(x, y(x, v1) + 1) for x in reversed(bas)]
                    )
                    painter.setBrush(
                        _degrade_vertical(
                            y(haut[6], v0),
                            y(bas[6], v1),
                            _eclaircir(teinte, 0.10),
                            _assombrir(teinte, 0.05),
                        )
                    )
                    painter.drawPolygon(champ)

                    # Sillons qui s'écartent avec la perspective
                    painter.setPen(
                        QPen(
                            _avec_alpha(_assombrir(teinte, 0.35), 62),
                            max(0.6, haie * 0.22),
                        )
                    )
                    for k in range(1, n_sillons):
                        t = k / n_sillons
                        xh = g + (d - g) * t + dx
                        xb = g + fg + (d + fd - g - fg) * t + dx
                        xm = (xh + xb) / 2
                        painter.drawPolyline(
                            QPolygonF(
                                [
                                    QPointF(xh, y(xh, v0)),
                                    QPointF(xm, y(xm, (v0 + v1) / 2)),
                                    QPointF(xb, y(xb, v1)),
                                ]
                            )
                        )
                    painter.setPen(Qt.PenStyle.NoPen)

                limites.append((g, fg, v0, v1))

        def buisson(x: float, v: float) -> None:
            r = haie * (0.55 + 0.75 * v) * rng.uniform(0.75, 1.30)
            if rng.random() < 0.06:
                r *= 1.8

            # Le voile de brume s'atténue par paliers en descendant
            voile = brume * (1 - 0.6 * round(v * 6) / 6)
            vert = _melanger(self.couleur_haie, self.couleur_ciel_bas, voile)
            clair = _melanger(vert, "#B9CC62", 0.24)
            ombres = _nuancier(vert.rgba(), _assombrir(vert, 0.22).rgba())
            lumieres = _nuancier(vert.rgba(), clair.rgba())
            ton = int(4 * rng.random())

            for xr in _repetitions(x, r * 2, periode):
                yr = y(xr, v)
                painter.setBrush(ombres[ton + 1])
                painter.drawEllipse(QPointF(xr, yr - r * 0.45), r * 1.45, r * 0.95)
                painter.setBrush(lumieres[4 - ton // 2])
                painter.drawEllipse(
                    QPointF(xr - r * 0.35, yr - r * 0.80), r * 0.75, r * 0.45
                )

        # Haies : le long des rangs, puis entre les champs
        for v in rangs[1:-1]:
            x = 0.0
            while x < periode:
                if rng.random() > 0.08:
                    buisson(x, v)
                x += haie * (0.75 + 0.75 * v)

        for g, fuite, v0, v1 in limites:
            longueur = abs(y(g, v1) - y(g, v0)) + abs(fuite)
            n = max(3, round(longueur / (haie * 1.0)))
            if rng.random() < 0.80:
                for k in range(n):
                    buisson(g + fuite * k / n, v0 + (v1 - v0) * k / n)

    def _peindre_coteau(self, painter, rng, periode, h, y_rail) -> None:
        """Versant de bocage dominé par un moulin."""
        onde = _profil(rng, periode, ((h * 1.5, 1.0), (h * 0.62, 0.35)))
        relief = lambda x: y_rail * (0.590 - 0.075 * onde(x))
        self._peindre_parcelles(
            painter,
            rng,
            periode,
            relief,
            y_rail * 0.90,
            (0.0, 0.17, 0.42, 1.0),
            h * 0.34,
            0.34,
            h * 0.0085,
        )

        # Bosquets, puis moulin au point le plus haut
        sommet = min((periode * i / 80 for i in range(80)), key=relief)
        for _ in range(5):
            x = rng.uniform(0.0, periode)
            if abs(x - sommet) < h * 0.16:
                continue
            for k in range(rng.randint(3, 6)):
                xa = x + k * h * 0.022
                taille = h * rng.uniform(0.035, 0.055)
                graine = rng.random()
                teinte = _melanger(self.couleur_feuillage, self.couleur_ciel_bas, 0.24)
                for xr in _repetitions(xa, taille, periode):
                    _dessiner_feuillage(
                        painter,
                        random.Random(graine),
                        xr,
                        relief(xr) - taille * 0.30,
                        taille * 0.42,
                        taille * 0.48,
                        teinte,
                        12,
                    )

        taille = h * 0.125
        for xr in _repetitions(sommet, taille, periode):
            _dessiner_moulin(painter, xr, relief(xr) + h * 0.006, taille)
        self._moulin = (sommet, relief(sommet) + h * 0.006, taille)

    def _peindre_village(self, painter, rng, periode, h, y_rail) -> None:
        """Village autour de son église, moissons et rangées de peupliers."""
        onde = _profil(rng, periode, ((h * 1.7, 1.0), (h * 0.75, 0.30)))
        relief = lambda x: y_rail * (0.765 - 0.030 * onde(x))
        x_village = periode * rng.uniform(0.18, 0.32)
        etendue = h * 0.52
        teinte = _melanger(self.couleur_feuillage, self.couleur_ciel_bas, 0.12)

        def arbres(x0, x1, n, taille_min, taille_max):
            for _ in range(n):
                x = rng.uniform(x0, x1)
                taille = h * rng.uniform(taille_min, taille_max)
                graine = rng.random()
                for xr in _repetitions(x, taille, periode):
                    _dessiner_feuillage(
                        painter,
                        random.Random(graine),
                        xr,
                        relief(xr) - taille * 0.38,
                        taille * 0.44,
                        taille * 0.52,
                        _assombrir(teinte, 0.05),
                        22,
                    )

        # Peupliers en rideau, derrière la crête
        x_rideau = (x_village + periode * 0.48) % periode
        for k in range(8):
            x = x_rideau + k * h * 0.038
            taille = h * rng.uniform(0.125, 0.165)
            graine = rng.random()
            for xr in _repetitions(x, taille, periode):
                _dessiner_peuplier(
                    painter,
                    random.Random(graine),
                    xr,
                    relief(xr) + h * 0.01,
                    taille,
                    teinte,
                    self.couleur_tronc,
                )

        # Village : arbres du fond, église, maisons
        arbres(x_village - etendue * 0.52, x_village + etendue * 0.60, 11, 0.055, 0.085)
        for xr in _repetitions(x_village, etendue, periode):
            _dessiner_eglise(painter, xr, relief(xr) + h * 0.008, h * 0.078)
        for k in range(9):
            t = k / 8 - 0.5
            x = x_village + t * etendue + rng.uniform(-0.01, 0.01) * h
            toit = _melanger("#B5583A", "#CB7A4B", rng.random())
            taille = h * rng.uniform(0.038, 0.050)
            y = h * rng.uniform(0.010, 0.026)
            graine = rng.random()
            for xr in _repetitions(x, taille * 3, periode):
                _dessiner_maison(
                    painter, random.Random(graine), xr, relief(xr) + y, taille, toit
                )

        # Champs du premier versant
        self._peindre_parcelles(
            painter,
            rng,
            periode,
            lambda x: relief(x) + h * 0.014,
            y_rail * 1.02,
            (0.0, 0.42, 1.0),
            h * 0.62,
            0.10,
            h * 0.013,
        )

        # Bottes de foin
        for k in range(7):
            x = x_rideau + h * (0.05 + 0.13 * k) + rng.uniform(-0.03, 0.03) * h
            v = rng.uniform(0.35, 0.80)
            taille = h * (0.020 + 0.016 * v)
            for xr in _repetitions(x, taille * 3, periode):
                y = relief(xr)
                _dessiner_botte(painter, xr, y + (y_rail - y) * v, taille)

        arbres(x_village - etendue * 0.75, x_village - etendue * 0.5, 3, 0.05, 0.075)
        arbres(x_village + etendue * 0.68, x_village + etendue * 0.95, 3, 0.05, 0.075)

    # --------------------------------------------------------------------------
    # Premier plan
    # --------------------------------------------------------------------------

    def _peindre_pre(self, painter, rng, periode, h, y_rail) -> None:
        """Pré clos, vaches, grands arbres et poteaux télégraphiques."""
        onde = _profil(rng, periode, ((h * 1.3, 1.0), (h * 0.5, 0.35)))
        relief = lambda x: y_rail * (0.915 - 0.012 * onde(x))
        herbe = _melanger(self.couleur_champ_2, "#6FA045", 0.45)

        # Haie irrégulière au fond du pré
        def buisson(p, i):
            r = h * rng.uniform(0.016, 0.030)
            _dessiner_feuillage(
                p, rng, 0.0, -r * 0.55, r * 1.15, r, self.couleur_haie, 12
            )

        buissons = _creer_vignettes(painter, 14, h * 0.10, h * 0.075, buisson)
        for i in range(round(periode / (h * 0.020))):
            x = i * h * 0.020
            _poser_vignette(painter, rng.choice(buissons), x, relief(x), periode)

        painter.fillPath(
            _chemin_relief(relief, periode, y_rail + 4, h * 0.03),
            _degrade_vertical(
                y_rail * 0.90, y_rail, _eclaircir(herbe, 0.16), _assombrir(herbe, 0.06)
            ),
        )

        # Arbres isolés, toujours entre deux poteaux
        n = max(2, round(periode / (h * 0.74)))
        for i in range(n):
            x = periode * (i + 0.5 + rng.uniform(0.24, 0.76)) / n
            taille = h * rng.uniform(0.20, 0.30)
            teinte = _melanger(
                self.couleur_feuillage,
                rng.choice(("#7E9A3C", "#3F7347")),
                rng.uniform(0.0, 0.45),
            )
            graine = rng.random()
            for xr in _repetitions(x, taille, periode):
                _dessiner_arbre(
                    painter,
                    random.Random(graine),
                    xr,
                    relief(xr) + h * 0.010,
                    taille,
                    teinte,
                    self.couleur_tronc,
                    60,
                )

        # Troupeau
        x = periode * rng.uniform(0.45, 0.60)
        for _ in range(6):
            x += h * rng.uniform(0.07, 0.15)
            y = y_rail * rng.uniform(0.935, 0.965)
            taille = h * 0.034
            graine = rng.random()
            for xr in _repetitions(x % periode, taille, periode):
                _dessiner_vache(painter, random.Random(graine), xr, y, taille)

        self._peindre_cloture(painter, periode, h, y_rail)
        if self.poteaux:
            self._peindre_poteaux(painter, periode, h, y_rail)

    def _peindre_cloture(self, painter, periode, h, y_rail) -> None:
        """Clôture de bois au bord du pré."""
        bois = QColor("#9A7C5A")
        n = round(periode / (h * 0.085))
        y = y_rail * 0.985

        painter.setPen(QPen(_assombrir(bois, 0.10), max(1.0, h * 0.0042)))
        for dy in (0.022, 0.036):
            painter.drawLine(QPointF(0.0, y - h * dy), QPointF(periode, y - h * dy))
        painter.setPen(Qt.PenStyle.NoPen)

        for i in range(n):
            for xr in _repetitions(periode * i / n, h * 0.01, periode):
                painter.setBrush(bois)
                painter.drawRect(QRectF(xr, y - h * 0.046, h * 0.008, h * 0.05))
                painter.setBrush(_assombrir(bois, 0.30))
                painter.drawRect(
                    QRectF(xr + h * 0.0055, y - h * 0.046, h * 0.0025, h * 0.05)
                )

    def _peindre_poteaux(self, painter, periode, h, y_rail) -> None:
        """Poteaux télégraphiques reliés par leurs fils."""
        n = max(2, round(periode / (h * 0.74)))
        pas = periode / n
        y_pied, hauteur = y_rail * 0.990, h * 0.27
        traverses = ((0.95, 0.036), (0.87, 0.028))

        for i in range(-1, n + 1):
            x = (i + 0.5) * pas

            for part, demi in traverses:
                y = y_pied - hauteur * part - h * 0.008
                painter.setBrush(Qt.BrushStyle.NoBrush)
                painter.setPen(QPen(_avec_alpha("#3E3A36", 150), max(0.6, h * 0.0014)))
                for sens in (-1, 1):
                    fil = QPainterPath(QPointF(x + sens * demi * h, y))
                    fil.quadTo(
                        QPointF(x + sens * demi * h + pas / 2, y + h * 0.052),
                        QPointF(x + sens * demi * h + pas, y),
                    )
                    painter.drawPath(fil)
                painter.setPen(Qt.PenStyle.NoPen)

                painter.setBrush(_assombrir(self.couleur_poteau, 0.12))
                painter.drawRect(
                    QRectF(
                        x - demi * h * 1.15, y + h * 0.008, demi * h * 2.3, h * 0.0075
                    )
                )
                painter.setBrush(QColor("#DDE8E4"))
                for sens in (-1, 1):
                    painter.drawRoundedRect(
                        QRectF(
                            x + sens * demi * h - h * 0.003,
                            y - h * 0.001,
                            h * 0.006,
                            h * 0.010,
                        ),
                        h * 0.002,
                        h * 0.002,
                    )

            degrade = QLinearGradient(x - h * 0.006, 0.0, x + h * 0.006, 0.0)
            degrade.setColorAt(0.0, _eclaircir(self.couleur_poteau, 0.22))
            degrade.setColorAt(1.0, _assombrir(self.couleur_poteau, 0.25))
            painter.setBrush(QBrush(degrade))
            painter.drawRect(
                QRectF(x - h * 0.0055, y_pied - hauteur, h * 0.011, hauteur)
            )

    def _peindre_talus(self, painter, rng, periode, h, y_rail) -> None:
        """Herbes folles et fleurs, derrière la voie puis devant le ballast."""
        herbe = _melanger(self.couleur_champ_2, "#5E8F3C", 0.60)
        painter.fillRect(
            QRectF(0.0, y_rail - h * 0.012, periode, h),
            _degrade_vertical(
                y_rail,
                h,
                _melanger(herbe, "#A9B565", 0.35),
                herbe,
                _assombrir(herbe, 0.18),
            ),
        )
        herbes = _nuancier(
            _assombrir(herbe, 0.22).rgba(), _melanger(herbe, "#D6DA80", 0.62).rgba(), 8
        )
        fleurs = ("#D8432F", "#D8432F", "#FFFFFF", "#F2CC3E", "#7C8FD6")

        def touffe(x, y, taille):
            brins = [
                (
                    rng.uniform(-0.5, 0.5),
                    rng.uniform(0.55, 1.0),
                    rng.uniform(-0.35, 0.35),
                )
                for _ in range(5)
            ]
            teinte = herbes[int(8 * rng.random())]
            fleur = QColor(rng.choice(fleurs)) if rng.random() < 0.20 else None
            for xr in _repetitions(x, taille, periode):
                painter.setBrush(teinte)
                for dx, haut, penche in brins:
                    base = xr + dx * taille * 0.7
                    painter.drawPolygon(
                        QPolygonF(
                            [
                                QPointF(base - taille * 0.06, y),
                                QPointF(base + penche * taille, y - haut * taille),
                                QPointF(base + taille * 0.06, y),
                            ]
                        )
                    )
                if fleur is not None:
                    xf, yf, rf = (
                        xr + brins[0][2] * taille,
                        y - taille * 0.95,
                        taille * 0.17,
                    )
                    painter.setBrush(fleur)
                    painter.drawEllipse(QPointF(xf, yf), rf, rf * 0.85)
                    painter.setBrush(_assombrir(fleur, 0.40))
                    painter.drawEllipse(QPointF(xf, yf), rf * 0.32, rf * 0.30)

        # Bord de voie, visible derrière les roues
        for i in range(round(periode / (h * 0.0085))):
            touffe(i * h * 0.0085, y_rail + h * 0.004, h * rng.uniform(0.014, 0.036))

        # Bas de l'image, sous le ballast
        y_debut = y_rail + min(80.0, h * 0.27)
        rangs = max(0, math.ceil((h - y_debut) / (h * 0.016)))
        for rang in range(rangs):
            y = y_debut + (rang + 1) * h * 0.016
            for i in range(round(periode / (h * 0.030))):
                touffe(
                    (i + rng.random()) * h * 0.030,
                    y + rng.uniform(0.0, 0.01) * h,
                    h * rng.uniform(0.012, 0.022) * (1 + 0.05 * rang),
                )

    # --------------------------------------------------------------------------
    # Dessin principal
    # --------------------------------------------------------------------------

    def _composer(
        self, painter: QPainter, w: float, distance: float, temps: float
    ) -> None:
        """Superpose les plans, du plus lointain au plus proche."""
        _poser_image(painter, self._ciel, 0.0, 0.0)

        for i, bande in enumerate(self._bandes):
            _poser_bande(painter, bande, w, distance, temps)

            # Ailes du moulin, sur le coteau
            if i == 2:
                x, y, taille = self._moulin
                x += _decalage(bande, distance, temps)
                while x < w + taille:
                    _dessiner_ailes(painter, x, y, taille, temps * 22.0)
                    x += bande.periode

    def peindre(
        self,
        painter: QPainter,
        rect_scene: QRectF,
        y_rail: float,
        distance: float = 0.0,
        **kwargs,
    ) -> None:
        """
        Dessine le paysage complet.

        Le paysage doit être peint avant :
            - la gare ;
            - les rails ;
            - le train.

        `distance` doit idéalement être la même distance globale que celle
        utilisée pour le défilement des rails.

        Paramètre spécifique dans `kwargs` :
            temps : float, en secondes. Par défaut, le temps écoulé depuis la
                création du paysage ; il anime les nuages et le moulin.
        """
        w, h = rect_scene.width(), rect_scene.height()
        if w <= 0 or h <= 0:
            return

        temps = float(kwargs.get("temps", time.monotonic() - self._horloge))
        ratio = painter.device().devicePixelRatioF()
        while not self.preparer(rect_scene, y_rail, ratio):
            pass

        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setClipRect(rect_scene, Qt.ClipOperation.IntersectClip)
        painter.translate(rect_scene.topLeft())
        self._composer(painter, w, distance, temps)
        painter.restore()
