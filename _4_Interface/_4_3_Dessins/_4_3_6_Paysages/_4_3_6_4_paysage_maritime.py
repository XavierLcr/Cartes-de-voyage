################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_6_Paysages                                    #
# 4.3.6.4 – Classe de création d'un paysage maritime                           #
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


## 2.1 -- Ciel et côte ---------------------------------------------------------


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


def _dessiner_cap(
    painter: QPainter,
    rng: random.Random,
    x: float,
    y: float,
    demi: float,
    hauteur: float,
    roche: QColor,
    herbe: QColor,
) -> None:
    """Cap rocheux : falaise à gauche, pente herbue vers la droite."""
    # Profil : à-pic, plateau, puis descente douce jusqu'à l'eau
    profil = [(-1.00, 0.0), (-0.96, 0.30), (-0.90, 0.62), (-0.84, 0.88), (-0.72, 0.98)]
    for k in range(1, 15):
        t = k / 14
        haut = 1.0 - 0.10 * t - 0.90 * max(0.0, (t - 0.40) / 0.60) ** 1.5
        profil.append((-0.72 + 1.72 * t, haut * rng.uniform(0.97, 1.03)))
    profil[-1] = (1.0, 0.0)
    points = [QPointF(x + px * demi, y - py * hauteur) for px, py in profil]

    contour = QPainterPath()
    contour.addPolygon(QPolygonF(points))
    contour.closeSubpath()
    painter.fillPath(
        contour,
        _degrade_vertical(
            y - hauteur, y, _eclaircir(roche, 0.30), roche, _assombrir(roche, 0.24)
        ),
    )

    painter.save()
    painter.setClipPath(contour)

    # Strates horizontales, puis pans d'ombre verticaux
    painter.setBrush(Qt.BrushStyle.NoBrush)
    for k in range(1, 7):
        ys = y - hauteur * k / 7
        painter.setPen(
            QPen(_avec_alpha(_assombrir(roche, 0.40), 70), max(0.6, hauteur * 0.018))
        )
        painter.drawPolyline(
            QPolygonF(
                [
                    QPointF(
                        x - demi + 2 * demi * i / 24,
                        ys + rng.uniform(-0.018, 0.018) * hauteur,
                    )
                    for i in range(25)
                ]
            )
        )
    painter.setPen(Qt.PenStyle.NoPen)
    for _ in range(15):
        xf = x + demi * rng.uniform(-0.96, 0.80)
        largeur = demi * rng.uniform(0.020, 0.055)
        haut = hauteur * rng.uniform(0.35, 1.0)
        clair = rng.random() < 0.4
        painter.setBrush(
            _avec_alpha(
                _eclaircir(roche, 0.45) if clair else _assombrir(roche, 0.42), 85
            )
        )
        painter.drawPolygon(
            QPolygonF(
                [
                    QPointF(xf, y - haut),
                    QPointF(xf + largeur, y - haut * 0.62),
                    QPointF(xf + largeur * 0.8, y),
                    QPointF(xf - largeur * 0.7, y),
                ]
            )
        )

    # Manteau d'herbe, plus épais du côté de la pente
    dessus = [p for p in points[3:]]
    dessous = [
        QPointF(
            p.x(),
            min(
                y,
                p.y()
                + hauteur * (0.10 + 0.34 * i / len(dessus)) * rng.uniform(0.7, 1.3),
            ),
        )
        for i, p in enumerate(dessus)
    ]
    painter.setBrush(
        _degrade_vertical(
            y - hauteur, y, _eclaircir(herbe, 0.18), _assombrir(herbe, 0.12)
        )
    )
    painter.drawPolygon(QPolygonF([*dessus, *reversed(dessous)]))
    for _ in range(26):
        i = rng.randrange(1, len(dessus) - 2)
        r = hauteur * rng.uniform(0.022, 0.050)
        painter.setBrush(_assombrir(herbe, rng.uniform(0.10, 0.32)))
        painter.drawEllipse(
            QPointF(
                dessus[i].x() + rng.uniform(-r, r),
                dessus[i].y() + r * rng.uniform(0.6, 3.0),
            ),
            r * 1.3,
            r * 0.8,
        )
    painter.restore()

    # Écueils et écume au pied
    for _ in range(16):
        xe = x + demi * rng.uniform(-1.12, 1.02)
        r = hauteur * rng.uniform(0.02, 0.07)
        painter.setBrush(_assombrir(roche, rng.uniform(0.18, 0.40)))
        painter.drawEllipse(QPointF(xe, y), r * 1.5, r)
    painter.setBrush(QColor(255, 255, 255, 215))
    for k in range(40):
        xe = x + demi * (-1.14 + 2.22 * k / 39)
        painter.drawEllipse(
            QPointF(xe, y + hauteur * rng.uniform(0.005, 0.030)),
            demi * rng.uniform(0.020, 0.050),
            hauteur * rng.uniform(0.012, 0.030),
        )


def _dessiner_phare(
    painter: QPainter, x: float, y: float, taille: float, mur: QColor, rouge: QColor
) -> None:
    """Phare rayé et sa maison de gardien, éclairés par la gauche."""

    def volume(couleur: QColor, demi: float) -> QBrush:
        degrade = QLinearGradient(x - demi, 0.0, x + demi, 0.0)
        degrade.setColorAt(0.0, _eclaircir(couleur, 0.35))
        degrade.setColorAt(0.45, couleur)
        degrade.setColorAt(1.0, _assombrir(couleur, 0.30))
        return QBrush(degrade)

    # Maison
    painter.setBrush(_assombrir(mur, 0.05))
    painter.drawRect(
        QRectF(x + taille * 0.06, y - taille * 0.15, taille * 0.30, taille * 0.15)
    )
    painter.setBrush(rouge)
    painter.drawPolygon(
        QPolygonF(
            [
                QPointF(x + taille * 0.04, y - taille * 0.14),
                QPointF(x + taille * 0.09, y - taille * 0.25),
                QPointF(x + taille * 0.33, y - taille * 0.25),
                QPointF(x + taille * 0.39, y - taille * 0.14),
            ]
        )
    )
    painter.setBrush(QColor("#4F6B7E"))
    for dx in (0.15, 0.26):
        painter.drawRect(
            QRectF(x + dx * taille, y - taille * 0.11, taille * 0.045, taille * 0.055)
        )

    # Tour : six anneaux qui se resserrent
    def demi(t: float) -> float:
        return taille * (0.092 - 0.034 * t)

    for k in range(6):
        t0, t1 = k / 6, (k + 1) / 6
        painter.setBrush(volume(rouge if k % 2 else mur, demi(t0)))
        painter.drawPolygon(
            QPolygonF(
                [
                    QPointF(x - demi(t0), y - taille * 0.74 * t0),
                    QPointF(x - demi(t1), y - taille * 0.74 * t1 - 0.5),
                    QPointF(x + demi(t1), y - taille * 0.74 * t1 - 0.5),
                    QPointF(x + demi(t0), y - taille * 0.74 * t0),
                ]
            )
        )
    painter.setBrush(QColor("#4F6B7E"))
    for t in (0.24, 0.56):
        painter.drawRoundedRect(
            QRectF(
                x - taille * 0.012,
                y - taille * (0.74 * t + 0.05),
                taille * 0.026,
                taille * 0.055,
            ),
            taille * 0.012,
            taille * 0.012,
        )

    # Galerie, lanterne et coupole
    painter.setBrush(QColor("#3E4B57"))
    painter.drawRect(
        QRectF(x - taille * 0.085, y - taille * 0.765, taille * 0.17, taille * 0.028)
    )
    halo = QRadialGradient(QPointF(x, y - taille * 0.82), taille * 0.16)
    halo.setColorAt(0.0, QColor(255, 238, 170, 190))
    halo.setColorAt(1.0, QColor(255, 238, 170, 0))
    painter.setBrush(QBrush(halo))
    painter.drawEllipse(QPointF(x, y - taille * 0.82), taille * 0.16, taille * 0.16)
    painter.setBrush(QColor("#FFF1B8"))
    painter.drawRect(
        QRectF(x - taille * 0.042, y - taille * 0.865, taille * 0.084, taille * 0.10)
    )
    painter.setBrush(QColor("#3E4B57"))
    for dx in (-0.045, -0.005, 0.037):
        painter.drawRect(
            QRectF(x + dx * taille, y - taille * 0.865, taille * 0.009, taille * 0.10)
        )
    dome = QPainterPath(QPointF(x - taille * 0.062, y - taille * 0.862))
    dome.quadTo(
        QPointF(x - taille * 0.045, y - taille * 0.945), QPointF(x, y - taille * 0.96)
    )
    dome.quadTo(
        QPointF(x + taille * 0.045, y - taille * 0.945),
        QPointF(x + taille * 0.062, y - taille * 0.862),
    )
    painter.fillPath(dome, volume(rouge, taille * 0.06))
    painter.setPen(QPen(QColor("#3E4B57"), max(0.7, taille * 0.010)))
    painter.drawLine(QPointF(x, y - taille * 0.95), QPointF(x, y - taille * 1.01))
    painter.setPen(Qt.PenStyle.NoPen)


## 2.2 -- En mer ---------------------------------------------------------------


def _dessiner_voilier(
    painter: QPainter, x: float, y: float, taille: float, voile: QColor, roulis: float
) -> None:
    """Voilier qui se balance de `roulis` degrés."""
    painter.save()
    painter.translate(x, y)

    # Reflet
    painter.setBrush(QColor(255, 255, 255, 60))
    painter.drawEllipse(QPointF(0.0, taille * 0.05), taille * 0.36, taille * 0.035)
    painter.setBrush(QColor(20, 70, 100, 70))
    painter.drawEllipse(QPointF(0.0, taille * 0.02), taille * 0.34, taille * 0.025)

    painter.rotate(roulis)
    painter.scale(taille, taille)
    painter.setBrush(QColor("#5B4636"))
    painter.drawRect(QRectF(-0.012, -0.98, 0.024, 0.90))

    grand_voile = QPainterPath(QPointF(0.03, -0.96))
    grand_voile.quadTo(QPointF(0.36, -0.50), QPointF(0.38, -0.16))
    grand_voile.lineTo(0.03, -0.16)
    grand_voile.closeSubpath()
    painter.fillPath(grand_voile, QColor("#DDE6EC"))
    foc = QPainterPath(QPointF(-0.03, -0.90))
    foc.quadTo(QPointF(-0.10, -0.42), QPointF(-0.36, -0.15))
    foc.lineTo(-0.03, -0.18)
    foc.closeSubpath()
    painter.fillPath(foc, voile)

    coque = QPainterPath(QPointF(-0.40, -0.10))
    coque.lineTo(0.42, -0.10)
    coque.quadTo(QPointF(0.36, 0.03), QPointF(0.24, 0.04))
    coque.lineTo(-0.24, 0.04)
    coque.quadTo(QPointF(-0.34, 0.0), QPointF(-0.40, -0.10))
    painter.fillPath(coque, QColor("#FAF6EC"))
    painter.setBrush(voile)
    painter.drawRect(QRectF(-0.36, -0.045, 0.74, 0.028))
    painter.restore()


def _dessiner_mouette(
    painter: QPainter, x: float, y: float, taille: float, battement: float
) -> None:
    """Mouette en vol ; `battement` va de -1 (ailes basses) à 1 (ailes hautes)."""
    leve = taille * (0.16 + 0.34 * battement)

    for sens in (-1, 1):
        aile = QPainterPath(QPointF(x, y - taille * 0.05))
        aile.quadTo(
            QPointF(x + sens * taille * 0.34, y - leve - taille * 0.16),
            QPointF(x + sens * taille, y - leve * 0.55),
        )
        aile.quadTo(
            QPointF(x + sens * taille * 0.42, y - leve * 0.75),
            QPointF(x, y + taille * 0.08),
        )
        painter.fillPath(aile, QColor("#FFFFFF") if sens < 0 else QColor("#DCE5EC"))
        painter.setBrush(QColor("#4B5660"))
        painter.drawPolygon(
            QPolygonF(
                [
                    QPointF(x + sens * taille, y - leve * 0.55),
                    QPointF(x + sens * taille * 0.80, y - leve * 0.86),
                    QPointF(x + sens * taille * 0.78, y - leve * 0.66),
                ]
            )
        )
    painter.setBrush(QColor("#FFFFFF"))
    painter.drawEllipse(QPointF(x, y), taille * 0.13, taille * 0.09)


## 2.3 -- Plage ----------------------------------------------------------------


def _dessiner_cabine(
    painter: QPainter, x: float, y: float, taille: float, couleur: QColor
) -> None:
    """Cabine de plage rayée."""
    demi, mur = taille * 0.30, taille * 0.62
    painter.setBrush(QColor(120, 95, 55, 75))
    painter.drawEllipse(QPointF(x + taille * 0.10, y), taille * 0.42, taille * 0.04)

    facade = QPainterPath(QPointF(x - demi, y))
    facade.lineTo(x - demi, y - mur)
    facade.lineTo(x, y - mur - taille * 0.27)
    facade.lineTo(x + demi, y - mur)
    facade.lineTo(x + demi, y)
    facade.closeSubpath()
    painter.fillPath(facade, QColor("#FFFBF2"))

    painter.save()
    painter.setClipPath(facade)
    painter.setBrush(couleur)
    for k in range(0, 9, 2):
        painter.drawRect(
            QRectF(x - demi + demi * 2 * k / 9, y - taille, demi * 2 / 9, taille)
        )
    painter.setBrush(QColor(60, 50, 40, 34))
    painter.drawRect(QRectF(x + demi * 0.35, y - taille, demi, taille))
    painter.restore()

    painter.setBrush(_assombrir(couleur, 0.12))
    painter.drawRect(
        QRectF(x - taille * 0.10, y - taille * 0.43, taille * 0.20, taille * 0.43)
    )
    painter.setBrush(QColor("#FFFBF2"))
    painter.drawEllipse(QPointF(x, y - taille * 0.32), taille * 0.038, taille * 0.038)
    painter.setPen(
        QPen(
            _assombrir(couleur, 0.20),
            taille * 0.050,
            Qt.PenStyle.SolidLine,
            Qt.PenCapStyle.RoundCap,
            Qt.PenJoinStyle.RoundJoin,
        )
    )
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawPolyline(
        QPolygonF(
            [
                QPointF(x - demi * 1.20, y - mur + taille * 0.04),
                QPointF(x, y - mur - taille * 0.28),
                QPointF(x + demi * 1.20, y - mur + taille * 0.04),
            ]
        )
    )
    painter.setPen(Qt.PenStyle.NoPen)


def _dessiner_parasol(
    painter: QPainter, x: float, y: float, taille: float, couleur: QColor, penche: float
) -> None:
    """Parasol rayé planté près d'une serviette."""
    painter.setBrush(QColor(120, 95, 55, 80))
    painter.drawEllipse(
        QPointF(x + taille * 0.22, y + taille * 0.02), taille * 0.52, taille * 0.07
    )

    # Serviette rayée
    for k in range(5):
        painter.setBrush(QColor("#FFFDF6") if k % 2 else couleur)
        x0 = x + taille * (0.10 + 0.14 * k)
        painter.drawPolygon(
            QPolygonF(
                [
                    QPointF(x0, y + taille * 0.10),
                    QPointF(x0 + taille * 0.14, y + taille * 0.10),
                    QPointF(x0 + taille * 0.20, y - taille * 0.02),
                    QPointF(x0 + taille * 0.06, y - taille * 0.02),
                ]
            )
        )

    painter.save()
    painter.translate(x, y)
    painter.rotate(penche)
    painter.setBrush(QColor("#F7F2E6"))
    painter.drawRect(
        QRectF(-taille * 0.014, -taille * 0.86, taille * 0.028, taille * 0.88)
    )

    toile = QPainterPath(QPointF(-taille * 0.50, -taille * 0.60))
    toile.cubicTo(
        QPointF(-taille * 0.40, -taille * 1.02),
        QPointF(taille * 0.40, -taille * 1.02),
        QPointF(taille * 0.50, -taille * 0.60),
    )
    for k in range(5, 0, -1):
        toile.quadTo(
            QPointF(taille * (-0.50 + 0.20 * (k - 0.5)), -taille * 0.665),
            QPointF(taille * (-0.50 + 0.20 * (k - 1)), -taille * 0.60),
        )
    painter.fillPath(toile, couleur)
    painter.save()
    painter.setClipPath(toile)
    painter.setBrush(QColor("#FFFDF6"))
    for bas in (-0.30, 0.10):
        painter.drawPolygon(
            QPolygonF(
                [
                    QPointF(0.0, -taille * 0.96),
                    QPointF(bas * taille, -taille * 0.55),
                    QPointF((bas + 0.20) * taille, -taille * 0.55),
                ]
            )
        )
    painter.setBrush(QColor(60, 40, 40, 30))
    painter.drawRect(QRectF(taille * 0.18, -taille, taille * 0.4, taille))
    painter.restore()
    painter.setBrush(_assombrir(couleur, 0.15))
    painter.drawEllipse(QPointF(0.0, -taille * 0.925), taille * 0.024, taille * 0.024)
    painter.restore()


def _dessiner_chateau(painter: QPainter, x: float, y: float, taille: float) -> None:
    """Château de sable et son petit drapeau."""
    sable = QColor("#D6B57C")
    painter.setBrush(_assombrir(sable, 0.14))
    painter.drawEllipse(QPointF(x, y), taille * 0.75, taille * 0.13)

    for dx, largeur, haut in (
        (-0.42, 0.26, 0.52),
        (0.42, 0.26, 0.48),
        (0.0, 0.62, 0.36),
        (0.0, 0.28, 0.78),
    ):
        degrade = QLinearGradient(
            x + (dx - largeur / 2) * taille, 0.0, x + (dx + largeur / 2) * taille, 0.0
        )
        degrade.setColorAt(0.0, _eclaircir(sable, 0.28))
        degrade.setColorAt(1.0, _assombrir(sable, 0.16))
        painter.setBrush(QBrush(degrade))
        gauche, sommet = x + (dx - largeur / 2) * taille, y - haut * taille
        painter.drawRect(QRectF(gauche, sommet, largeur * taille, haut * taille))
        creneaux = 3 if largeur < 0.5 else 5
        pas = largeur * taille / (2 * creneaux - 1)
        for k in range(creneaux):
            painter.drawRect(QRectF(gauche + 2 * k * pas, sommet - pas * 0.9, pas, pas))
    painter.setBrush(_assombrir(sable, 0.42))
    painter.drawRoundedRect(
        QRectF(x - taille * 0.07, y - taille * 0.20, taille * 0.14, taille * 0.20),
        taille * 0.06,
        taille * 0.06,
    )
    painter.setPen(QPen(QColor("#6B4F38"), max(0.6, taille * 0.03)))
    painter.drawLine(QPointF(x, y - taille * 0.80), QPointF(x, y - taille * 1.12))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor("#D9483B"))
    painter.drawPolygon(
        QPolygonF(
            [
                QPointF(x, y - taille * 1.12),
                QPointF(x + taille * 0.24, y - taille * 1.04),
                QPointF(x, y - taille * 0.96),
            ]
        )
    )


def _dessiner_oyats(
    painter: QPainter,
    rng: random.Random,
    x: float,
    y: float,
    taille: float,
    couleur: QColor,
) -> None:
    """Touffe d'oyats aux longues feuilles arquées."""
    painter.setBrush(Qt.BrushStyle.NoBrush)

    for _ in range(20):
        angle = rng.gauss(0.10, 0.42)
        longueur = taille * rng.uniform(0.60, 1.0)
        base = x + rng.uniform(-0.12, 0.12) * taille
        feuille = QPainterPath(QPointF(base, y))
        feuille.quadTo(
            QPointF(base + math.sin(angle) * longueur * 0.35, y - longueur * 0.75),
            QPointF(
                base + math.sin(angle) * longueur,
                y - math.cos(angle * 1.15) * longueur * 0.92,
            ),
        )
        teinte = _melanger(
            _assombrir(couleur, 0.25),
            "#E2D995",
            0.45 - 0.45 * angle + rng.uniform(-0.12, 0.12),
        )
        painter.setPen(
            QPen(
                teinte,
                max(0.7, taille * 0.020),
                Qt.PenStyle.SolidLine,
                Qt.PenCapStyle.RoundCap,
            )
        )
        painter.drawPath(feuille)
    painter.setPen(Qt.PenStyle.NoPen)


def _dessiner_coquillage(
    painter: QPainter, rng: random.Random, x: float, y: float, taille: float
) -> None:
    """Étoile de mer, coquille Saint-Jacques ou galet."""
    genre = rng.choice(("etoile", "coquille", "coquille", "galet", "galet", "galet"))
    painter.save()
    painter.translate(x, y)
    painter.setBrush(QColor(120, 95, 55, 70))
    painter.drawEllipse(
        QPointF(taille * 0.10, taille * 0.16), taille * 0.52, taille * 0.24
    )
    painter.scale(1.0, 0.72)
    painter.rotate(rng.uniform(-35.0, 35.0))

    if genre == "etoile":
        painter.setBrush(QColor(rng.choice(("#E5794C", "#D95F52", "#E9A04F"))))
        painter.drawPolygon(
            QPolygonF(
                [
                    QPointF(
                        math.sin(math.pi * k / 5) * taille * (0.24 if k % 2 else 0.62),
                        -math.cos(math.pi * k / 5) * taille * (0.24 if k % 2 else 0.62),
                    )
                    for k in range(10)
                ]
            )
        )
        painter.setBrush(QColor(255, 235, 200, 150))
        for k in range(5):
            a = math.tau * k / 5
            painter.drawEllipse(
                QPointF(math.sin(a) * taille * 0.28, -math.cos(a) * taille * 0.28),
                taille * 0.035,
                taille * 0.035,
            )
    elif genre == "coquille":
        teinte = QColor(rng.choice(("#FBE9DC", "#F4CDBB", "#FFF6E8")))
        coquille = QPainterPath(QPointF(0.0, taille * 0.40))
        coquille.cubicTo(
            QPointF(-taille * 0.75, -taille * 0.05),
            QPointF(-taille * 0.40, -taille * 0.50),
            QPointF(0.0, -taille * 0.46),
        )
        coquille.cubicTo(
            QPointF(taille * 0.40, -taille * 0.50),
            QPointF(taille * 0.75, -taille * 0.05),
            QPointF(0.0, taille * 0.40),
        )
        painter.fillPath(coquille, teinte)
        painter.setPen(QPen(_assombrir(teinte, 0.24), max(0.5, taille * 0.045)))
        for a in (-0.75, -0.38, 0.0, 0.38, 0.75):
            painter.drawLine(
                QPointF(0.0, taille * 0.34),
                QPointF(math.sin(a) * taille * 0.52, -math.cos(a) * taille * 0.42),
            )
        painter.setPen(Qt.PenStyle.NoPen)
    else:
        teinte = QColor(rng.choice(("#A9A79F", "#C9BFAE", "#8F9497")))
        painter.setBrush(teinte)
        painter.drawEllipse(QPointF(0.0, 0.0), taille * 0.42, taille * 0.32)
        painter.setBrush(_eclaircir(teinte, 0.35))
        painter.drawEllipse(
            QPointF(-taille * 0.12, -taille * 0.10), taille * 0.18, taille * 0.10
        )
    painter.restore()


# 3 -- Classe de paysage -------------------------------------------------------


class PaysageMaritime:
    """
    Paysage de bord de mer lumineux, qui défile derrière le train.

    Le décor contient :
        - un ciel, son soleil et des nuages qui dérivent ;
        - des îles lointaines, puis un cap rocheux et son phare ;
        - une mer parcourue de vagues et de reflets, avec ses voiliers ;
        - une plage léchée par l'écume, avec cabines, parasols et ponton ;
        - des mouettes ;
        - des dunes plantées d'oyats au premier plan.

    Chaque plan est peint une seule fois, sur une bande qui se répète sans
    raccord et défile à sa propre vitesse. Les vagues, l'écume, les voiliers
    et les mouettes bougent aussi quand le train est à l'arrêt.
    """

    def __init__(
        self,
        graine: int = 58,
        couleur_ciel_haut: QColor | str = "#6DB6EC",
        couleur_ciel_bas: QColor | str = "#F3FAFB",
        couleur_mer_haut: QColor | str = "#3587B8",
        couleur_mer_bas: QColor | str = "#6CCBCF",
        couleur_plage: QColor | str = "#F0DBAE",
        couleur_ecume: QColor | str = "#FFFFFF",
        couleur_falaise: QColor | str = "#CDB08A",
        couleur_promenade: QColor | str = "#B08F6B",
        couleur_bois_ponton: QColor | str = "#9A7452",
        couleur_phare: QColor | str = "#FBF6EC",
        couleur_toit_phare: QColor | str = "#D2483E",
        couleur_vegetation: QColor | str = "#7FA052",
        coucher_soleil: bool = False,
        avec_ponton: bool = True,
        avec_phare: bool = True,
        avec_mouettes: bool = True,
        n_nuages: int = 5,
        n_mouettes: int = 6,
        n_oyats: int = 14,
    ):
        self.graine = int(graine)

        self.couleur_ciel_haut = _qcolor(couleur_ciel_haut)
        self.couleur_ciel_bas = _qcolor(couleur_ciel_bas)
        self.couleur_mer_haut = _qcolor(couleur_mer_haut)
        self.couleur_mer_bas = _qcolor(couleur_mer_bas)
        self.couleur_plage = _qcolor(couleur_plage)
        self.couleur_ecume = _qcolor(couleur_ecume)
        self.couleur_falaise = _qcolor(couleur_falaise)
        self.couleur_promenade = _qcolor(couleur_promenade)
        self.couleur_bois_ponton = _qcolor(couleur_bois_ponton)
        self.couleur_phare = _qcolor(couleur_phare)
        self.couleur_toit_phare = _qcolor(couleur_toit_phare)
        self.couleur_vegetation = _qcolor(couleur_vegetation)

        self.coucher_soleil = coucher_soleil
        self.avec_ponton = avec_ponton
        self.avec_phare = avec_phare
        self.avec_mouettes = avec_mouettes
        self.n_nuages = max(0, int(n_nuages))
        self.n_mouettes = max(0, int(n_mouettes))
        self.n_oyats = max(0, int(n_oyats))

        # Au couchant, le ciel et la mer changent de couleurs.
        if coucher_soleil:
            self.couleur_ciel_haut = QColor("#66639F")
            self.couleur_ciel_bas = QColor("#FFD9A6")
            self.couleur_mer_haut = QColor("#D98C7C")
            self.couleur_mer_bas = QColor("#6F7FA8")

        self.voiliers = self._generer_voiliers()
        self.mouettes = self._generer_mouettes()
        self.reflets = self._generer_reflets()

        self._horloge = time.monotonic()
        self._cle = None
        self._ciel = None
        self._plans = []
        self._bandes = []
        self._rivage = None

    # --------------------------------------------------------------------------
    # Génération des éléments animés
    # --------------------------------------------------------------------------

    def _generer_voiliers(self) -> list[dict]:
        """Pré-génère les voiliers, du plus lointain au plus proche."""
        rng = random.Random(self.graine + 1709)
        return [
            {
                "x": (i + rng.uniform(0.1, 0.9)) / 4,
                "p": p,
                "derive": rng.choice((-1, 1)) * rng.uniform(0.006, 0.012),
                "phase": rng.uniform(0.0, math.tau),
                "voile": QColor(couleur),
            }
            for i, (p, couleur) in enumerate(
                zip(
                    (0.07, 0.14, 0.26, 0.42),
                    rng.sample(
                        ("#E2574C", "#F2B544", "#FFFFFF", "#3E7CB1", "#F08A5D"), 4
                    ),
                )
            )
        ]

    def _generer_mouettes(self) -> list[dict]:
        """Pré-génère les mouettes du ciel."""
        rng = random.Random(self.graine + 2203)
        return [
            {
                "x": rng.random(),
                "y": rng.uniform(0.10, 0.36),
                "taille": rng.uniform(0.65, 1.20),
                "derive": rng.uniform(0.020, 0.050),
                "phase": rng.uniform(0.0, math.tau),
            }
            for _ in range(self.n_mouettes)
        ]

    def _generer_reflets(self) -> list[dict]:
        """Pré-génère les éclats du soleil sur l'eau."""
        rng = random.Random(self.graine + 4811)
        return [
            {
                "p": rng.random() ** 1.3,
                "dx": rng.gauss(0.0, 0.42),
                "phase": rng.uniform(0.0, math.tau),
                "rythme": rng.uniform(1.2, 3.0),
            }
            for _ in range(70)
        ]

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
            bande(self._peindre_nuages, 1.8, 0.0, r * 0.58, 0.007, 1.8),
            bande(self._peindre_iles, 1.8, r * 0.44, r * 0.62, 0.011),
            bande(self._peindre_cap, 2.4, r * 0.22, r * 0.66, 0.025),
            bande(self._peindre_houle_loin, 1.7, r * 0.60, r * 0.72, 0.040, -2.0),
            bande(self._peindre_houle_moyenne, 1.8, r * 0.64, r * 0.82, 0.067, 3.0),
            bande(self._peindre_houle_proche, 1.9, r * 0.70, r * 0.95, 0.105, -4.0),
            bande(self._peindre_sable, 2.6, r * 0.84, r + 2, 0.145),
            bande(self._peindre_ecume_large, 2.6, r * 0.76, r, 0.145),
            bande(self._peindre_ecume_bord, 2.6, r * 0.76, r, 0.145),
            bande(self._peindre_plage, 2.6, r * 0.60, r + 2, 0.145),
            bande(self._peindre_dunes, 2.8, r * 0.78, r + 2, 0.24),
            bande(self._peindre_bord_de_voie, 2.4, r - h * 0.06, h, 1.0),
        ]

    def _position_soleil(self, w: float, h: float, y_rail: float) -> tuple:
        """Centre et rayon du soleil."""
        if self.coucher_soleil:
            return w * 0.24, y_rail * 0.50, h * 0.075
        return w * 0.20, y_rail * 0.20, h * 0.052

    def _creer_ciel(self, w: float, h: float, y_rail: float, ratio: float) -> QImage:
        """Peint le ciel, le soleil et le fond de la mer, immobiles."""
        image = QImage(
            math.ceil(w * ratio), math.ceil(h * ratio), QImage.Format.Format_RGB32
        )
        image.setDevicePixelRatio(ratio)
        horizon = y_rail * 0.605
        scene = QRectF(0.0, 0.0, w + 1, h + 1)
        milieu = "#E58F76" if self.coucher_soleil else "#B7DDF5"

        painter = QPainter(image)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.fillRect(
            scene,
            _degrade_vertical(
                0.0, horizon, self.couleur_ciel_haut, milieu, self.couleur_ciel_bas
            ),
        )

        # Soleil
        x, y, rayon = self._position_soleil(w, h, y_rail)
        halo = QRadialGradient(QPointF(x, y), rayon * 7)
        halo.setColorAt(0.0, QColor(255, 253, 238, 235))
        halo.setColorAt(0.25, QColor(255, 253, 240, 105))
        halo.setColorAt(1.0, QColor(255, 253, 240, 0))
        painter.fillRect(scene, QBrush(halo))
        disque = QRadialGradient(QPointF(x, y), rayon)
        disque.setColorAt(0.0, QColor("#FFFFF6"))
        disque.setColorAt(0.75, QColor("#FFF3C0"))
        disque.setColorAt(1.0, QColor("#FFE28E"))
        painter.setBrush(QBrush(disque))
        painter.drawEllipse(QPointF(x, y), rayon, rayon)

        # Mer : profonde au large, transparente près du sable
        mer = QRectF(0.0, horizon, w + 1, h - horizon + 1)
        painter.fillRect(
            mer,
            _degrade_vertical(
                horizon,
                y_rail * 0.93,
                self.couleur_mer_haut,
                _melanger(self.couleur_mer_haut, self.couleur_mer_bas, 0.62),
                self.couleur_mer_bas,
            ),
        )
        nappe = QRadialGradient(QPointF(0.0, 0.0), 1.0)
        nappe.setColorAt(0.0, QColor(255, 250, 220, 150))
        nappe.setColorAt(1.0, QColor(255, 250, 220, 0))
        painter.setClipRect(mer)
        painter.translate(x, horizon)
        painter.scale(h * 0.34, y_rail * 0.30)
        painter.setBrush(QBrush(nappe))
        painter.drawEllipse(QPointF(0.0, 0.0), 1.0, 1.0)
        painter.end()
        return image

    def _teinter(self, painter: QPainter, periode: float, h: float) -> None:
        """Réchauffe et assombrit ce qui est déjà peint, au couchant."""
        if not self.coucher_soleil:
            return

        painter.save()
        painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceAtop)
        painter.fillRect(QRectF(0.0, 0.0, periode, h + 1), QColor(150, 74, 92, 84))
        painter.restore()

    # --------------------------------------------------------------------------
    # Lointain
    # --------------------------------------------------------------------------

    def _peindre_nuages(self, painter, rng, periode, h, y_rail) -> None:
        """Cumulus de beau temps, plus petits près de l'horizon."""
        for i in range(self.n_nuages):
            x = periode * (i + rng.uniform(0.20, 0.80)) / self.n_nuages
            t = (i * 0.618 + rng.uniform(0.0, 0.25)) % 1.0
            largeur = h * (0.44 - 0.28 * t) * rng.uniform(0.85, 1.15)
            graine = rng.random()
            for xr in _repetitions(x, largeur, periode):
                _dessiner_nuage(
                    painter, random.Random(graine), xr, h * (0.13 + 0.21 * t), largeur
                )
        self._teinter(painter, periode, h)

    def _peindre_iles(self, painter, rng, periode, h, y_rail) -> None:
        """Îles bleutées posées sur l'horizon."""
        for voile, hauteur in ((0.62, 0.036), (0.42, 0.026)):
            for i in range(3):
                x = periode * (i + rng.uniform(0.1, 0.9)) / 3
                demi = h * rng.uniform(0.16, 0.34)
                bosses = [
                    (
                        rng.uniform(-0.60, 0.60),
                        rng.uniform(0.14, 0.40),
                        rng.uniform(0.35, 0.85),
                    )
                    for _ in range(6)
                ]
                teinte = _melanger("#5E8FA6", self.couleur_ciel_bas, voile)
                for xr in _repetitions(x, demi, periode):
                    points = []
                    for k in range(41):
                        u = k / 20 - 1
                        haut = sum(
                            a * math.exp(-(((u - c) / l) ** 2)) for c, l, a in bosses
                        )
                        points.append(
                            QPointF(
                                xr + u * demi,
                                y_rail * 0.607
                                - h * hauteur * haut * (1 - u * u) * 0.75,
                            )
                        )
                    painter.setBrush(
                        _degrade_vertical(
                            y_rail * 0.52,
                            y_rail * 0.607,
                            teinte,
                            _melanger(teinte, self.couleur_ciel_bas, 0.40),
                        )
                    )
                    painter.drawPolygon(QPolygonF(points))
        self._teinter(painter, periode, h)

    def _peindre_cap(self, painter, rng, periode, h, y_rail) -> None:
        """Cap rocheux, son phare, et une aiguille isolée."""
        y = y_rail * 0.632
        x = periode * rng.uniform(0.40, 0.55)
        demi, hauteur = h * 0.36, h * 0.105
        roche = _melanger(self.couleur_falaise, self.couleur_ciel_bas, 0.14)
        herbe = _melanger(self.couleur_vegetation, self.couleur_ciel_bas, 0.14)
        graine = rng.random()

        for xr in _repetitions(x, demi * 1.6, periode):
            _dessiner_cap(
                painter,
                random.Random(graine),
                xr - demi * 1.32,
                y,
                demi * 0.13,
                hauteur * 0.52,
                roche,
                herbe,
            )
            if self.avec_phare:
                _dessiner_phare(
                    painter,
                    xr - demi * 0.62,
                    y - hauteur * 0.93,
                    h * 0.185,
                    self.couleur_phare,
                    self.couleur_toit_phare,
                )
            _dessiner_cap(
                painter, random.Random(graine + 1), xr, y, demi, hauteur, roche, herbe
            )

        # Second cap, plus bas et plus loin
        x2 = (x + periode * 0.5) % periode
        voile = lambda c: _melanger(c, self.couleur_ciel_bas, 0.40)
        for xr in _repetitions(x2, h * 0.30, periode):
            _dessiner_cap(
                painter,
                random.Random(graine + 2),
                xr,
                y_rail * 0.617,
                h * 0.24,
                h * 0.058,
                voile(self.couleur_falaise),
                voile(self.couleur_vegetation),
            )
        self._teinter(painter, periode, h)

    # --------------------------------------------------------------------------
    # Mer
    # --------------------------------------------------------------------------

    def _peindre_houle(
        self,
        painter: QPainter,
        rng: random.Random,
        periode: float,
        h: float,
        y_haut: float,
        y_bas: float,
        longueurs: tuple[float, float],
        densite: float,
    ) -> None:
        """Vaguelettes en croissant : une crête claire sur un creux sombre."""
        creux = _assombrir(self.couleur_mer_haut, 0.22)
        n = round(periode / h * densite)

        for y in sorted(rng.uniform(y_haut, y_bas) for _ in range(n)):
            v = (y - y_haut) / (y_bas - y_haut)
            x = rng.uniform(0.0, periode)
            demi = (
                h
                * (longueurs[0] + (longueurs[1] - longueurs[0]) * v)
                * rng.uniform(0.6, 1.4)
            )
            fleche = demi * rng.uniform(0.10, 0.17)
            crete = rng.random() < 0.55
            alpha = rng.randint(110, 215) if crete else rng.randint(38, 78)
            couleur = _avec_alpha(self.couleur_ecume if crete else creux, alpha)

            for xr in _repetitions(x, demi, periode):
                vague = QPainterPath(QPointF(xr - demi, y))
                vague.quadTo(
                    QPointF(xr - demi * 0.35, y - fleche),
                    QPointF(xr, y - fleche * 0.55),
                )
                vague.quadTo(
                    QPointF(xr + demi * 0.40, y - fleche * 0.95), QPointF(xr + demi, y)
                )
                vague.quadTo(
                    QPointF(xr + demi * 0.35, y - fleche * 0.25),
                    QPointF(xr, y + fleche * 0.02),
                )
                vague.quadTo(
                    QPointF(xr - demi * 0.40, y - fleche * 0.35), QPointF(xr - demi, y)
                )
                painter.fillPath(vague, couleur)

    def _peindre_houle_loin(self, painter, rng, periode, h, y_rail) -> None:
        self._peindre_houle(
            painter, rng, periode, h, y_rail * 0.612, y_rail * 0.70, (0.010, 0.026), 70
        )

    def _peindre_houle_moyenne(self, painter, rng, periode, h, y_rail) -> None:
        self._peindre_houle(
            painter, rng, periode, h, y_rail * 0.68, y_rail * 0.80, (0.026, 0.050), 38
        )

    def _peindre_houle_proche(self, painter, rng, periode, h, y_rail) -> None:
        self._peindre_houle(
            painter, rng, periode, h, y_rail * 0.77, y_rail * 0.90, (0.050, 0.085), 22
        )

    # --------------------------------------------------------------------------
    # Plage
    # --------------------------------------------------------------------------

    def _peindre_sable(self, painter, rng, periode, h, y_rail) -> None:
        """Le sable seul : l'écume vient ensuite le recouvrir."""
        onde = _profil(
            rng, periode, ((h * 1.1, 1.0), (h * 0.45, 0.40), (h * 0.18, 0.12))
        )
        self._rivage = lambda x: y_rail * (0.885 - 0.012 * onde(x))

        painter.fillPath(
            _chemin_relief(self._rivage, periode, y_rail + 4, h * 0.02),
            _degrade_vertical(
                y_rail * 0.875,
                y_rail,
                _assombrir(self.couleur_plage, 0.13),
                self.couleur_plage,
                _eclaircir(self.couleur_plage, 0.16),
            ),
        )

        # Frange de sable que l'eau vient de mouiller
        mouille = [periode * i / 160 for i in range(-1, 162)]
        painter.setBrush(QColor(150, 116, 70, 62))
        painter.drawPolygon(
            QPolygonF(
                [QPointF(x, self._rivage(x) - 2) for x in mouille]
                + [QPointF(x, self._rivage(x) + h * 0.031) for x in reversed(mouille)]
            )
        )

        grains = _nuancier(
            _assombrir(self.couleur_plage, 0.20).rgba(),
            _eclaircir(self.couleur_plage, 0.40).rgba(),
        )
        for _ in range(round(periode / h * 130)):
            x = rng.uniform(0.0, periode)
            haut = self._rivage(x) + h * 0.016
            painter.setBrush(grains[int(5 * rng.random())])
            painter.drawEllipse(
                QPointF(x, rng.uniform(haut, y_rail)),
                h * rng.uniform(0.0015, 0.0050),
                h * 0.0009,
            )
        self._teinter(painter, periode, h)

    def _peindre_ecume(
        self,
        painter: QPainter,
        rng: random.Random,
        periode: float,
        h: float,
        avance: float,
        opacite: float,
    ) -> None:
        """
        Nappe d'eau transparente bordée d'écume, qui épouse le rivage.

        `avance` est sa position sur le sable, en part de la hauteur.
        """
        bord = _profil(rng, periode, ((h * 0.34, 1.0), (h * 0.13, 0.55)))
        frange = _profil(rng, periode, ((h * 0.20, 1.0), (h * 0.075, 0.8)))
        n = round(periode / (h * 0.014))
        xs = [periode * i / n for i in range(-1, n + 2)]
        front = [self._rivage(x) + h * (avance + 0.0045 * bord(x)) for x in xs]

        def ruban(haut: float, bas: Callable[[float], float], couleur: QColor) -> None:
            """Remplit la zone comprise entre deux décalages du bord de l'eau."""
            painter.setBrush(couleur)
            painter.drawPolygon(
                QPolygonF(
                    [QPointF(x, y + h * haut) for x, y in zip(xs, front)]
                    + [
                        QPointF(x, y + h * bas(x))
                        for x, y in zip(xs[::-1], front[::-1])
                    ]
                )
            )

        # L'eau s'éclaircit par paliers en approchant du bord
        eau = _eclaircir(self.couleur_mer_bas, 0.26)
        for haut, alpha in ((-0.078, 70), (-0.056, 90), (-0.036, 120)):
            ruban(haut, lambda x: 0.0, _avec_alpha(eau, round(alpha * opacite)))

        for dy, epaisseur, alpha in (
            (-0.023, 0.0028, 125),
            (-0.011, 0.0024, 155),
            (0.0, 0.0068, 245),
        ):
            ruban(
                dy,
                lambda x: dy + epaisseur * (1.0 + 0.55 * frange(x)),
                _avec_alpha(self.couleur_ecume, round(alpha * opacite)),
            )
        self._teinter(painter, periode, h)

    def _peindre_ecume_large(self, painter, rng, periode, h, y_rail) -> None:
        """Vague qui se retire."""
        self._peindre_ecume(painter, rng, periode, h, -0.012, 0.65)

    def _peindre_ecume_bord(self, painter, rng, periode, h, y_rail) -> None:
        """Vague qui vient mourir sur le sable."""
        self._peindre_ecume(painter, rng, periode, h, 0.002, 1.0)

    def _peindre_ponton(self, painter, x: float, h: float, y_rail: float) -> None:
        """Ponton de bois qui s'avance vers le large et s'achève par un abri."""
        bois = self.couleur_bois_ponton
        y0, y1 = y_rail * 0.925, y_rail * 0.722
        x1 = x + h * 0.21

        def bord(t: float, cote: int) -> QPointF:
            # La perspective resserre le tablier vers le large
            u = t**0.72
            return QPointF(
                x + (x1 - x) * u + cote * h * (0.040 - 0.024 * u), y0 + (y1 - y0) * u
            )

        # Pieux et leurs reflets
        for k in range(1, 8):
            t = k / 7
            for cote in (-1, 1):
                p = bord(t, cote)
                largeur = h * (0.0085 - 0.0045 * t)
                haut = h * (0.040 - 0.022 * t)
                if k > 2:
                    painter.setBrush(_avec_alpha(_assombrir(bois, 0.45), 60))
                    painter.drawRect(
                        QRectF(p.x() - largeur / 2, p.y() + haut, largeur, haut * 0.9)
                    )
                painter.setBrush(_assombrir(bois, 0.32 if cote > 0 else 0.18))
                painter.drawRect(QRectF(p.x() - largeur / 2, p.y(), largeur, haut))

        # Tablier et planches
        painter.setBrush(_assombrir(bois, 0.35))
        painter.drawPolygon(
            QPolygonF(
                [
                    bord(0, -1) + QPointF(0, h * 0.010),
                    bord(1, -1) + QPointF(0, h * 0.005),
                    bord(1, 1) + QPointF(0, h * 0.005),
                    bord(0, 1) + QPointF(0, h * 0.010),
                ]
            )
        )
        for k in range(22):
            t0, t1 = k / 22, (k + 0.86) / 22
            painter.setBrush(_eclaircir(bois, 0.12 + 0.10 * ((k * 7) % 5) / 4))
            painter.drawPolygon(
                QPolygonF([bord(t0, -1), bord(t1, -1), bord(t1, 1), bord(t0, 1)])
            )

        # Garde-corps
        for cote in (-1, 1):
            for k in range(8):
                t = k / 7
                p = bord(t, cote)
                haut, largeur = h * (0.036 - 0.021 * t), h * (0.005 - 0.0026 * t)
                painter.setBrush(_eclaircir(bois, 0.26))
                painter.drawRect(
                    QRectF(p.x() - largeur / 2, p.y() - haut, largeur, haut)
                )
            for part in (1.0, 0.55):
                painter.setPen(QPen(_eclaircir(bois, 0.30), max(0.7, h * 0.0024)))
                painter.drawPolyline(
                    QPolygonF(
                        [
                            bord(k / 7, cote)
                            - QPointF(0, part * h * (0.036 - 0.021 * k / 7))
                            for k in range(8)
                        ]
                    )
                )
                painter.setPen(Qt.PenStyle.NoPen)

        # Abri au bout
        c, t = QPointF(x1, y1), h * 0.062
        painter.setBrush(_assombrir(bois, 0.28))
        for dx in (-0.52, -0.18, 0.18, 0.50):
            painter.drawRect(
                QRectF(c.x() + dx * t, c.y() - t * 0.62, t * 0.055, t * 0.72)
            )
        painter.setBrush(_eclaircir(bois, 0.05))
        painter.drawRect(QRectF(c.x() - t * 0.68, c.y() + t * 0.02, t * 1.36, t * 0.10))
        painter.setBrush(
            _degrade_vertical(
                c.y() - t * 1.1,
                c.y() - t * 0.5,
                _eclaircir(self.couleur_toit_phare, 0.18),
                _assombrir(self.couleur_toit_phare, 0.12),
            )
        )
        painter.drawPolygon(
            QPolygonF(
                [
                    QPointF(c.x() - t * 0.80, c.y() - t * 0.55),
                    QPointF(c.x() - t * 0.22, c.y() - t * 1.05),
                    QPointF(c.x() + t * 0.22, c.y() - t * 1.05),
                    QPointF(c.x() + t * 0.80, c.y() - t * 0.55),
                ]
            )
        )

    def _peindre_plage(self, painter, rng, periode, h, y_rail) -> None:
        """Ponton, cabines, parasols et château de sable."""
        if self.avec_ponton:
            x = periode * 0.10
            for xr in _repetitions(x, h * 0.4, periode):
                self._peindre_ponton(painter, xr, h, y_rail)

        # Caillebotis devant les cabines
        x_cabines, pas, n = periode * 0.38, h * 0.082, 7
        for k in range(round(n * 4.6)):
            for xr in _repetitions(
                x_cabines + (k / 4.6 - 0.55) * pas, h * 0.1, periode
            ):
                painter.setBrush(_assombrir(self.couleur_promenade, 0.05 * (k % 3)))
                painter.drawRect(QRectF(xr, y_rail * 0.943, pas / 5.2, h * 0.009))

        teintes = (
            "#3E8FC4",
            "#E2574C",
            "#F0B23F",
            "#4FA58B",
            "#E8875A",
            "#5E79C2",
            "#D96A8F",
        )
        for k in range(n):
            x = x_cabines + k * pas
            for xr in _repetitions(x, h * 0.1, periode):
                _dessiner_cabine(
                    painter, xr, y_rail * 0.943, h * 0.118, QColor(teintes[k])
                )

        # Parasols, chacun dans son coin de plage
        n = max(3, round(periode * 0.42 / (h * 0.20)))
        for k in range(n):
            x = (
                periode * (0.38 + 0.02)
                + pas * 7
                + (periode * 0.46 - pas * 4) * (k + 0.5) / n
            )
            x += h * rng.uniform(-0.035, 0.035)
            y = y_rail * rng.uniform(0.938, 0.968)
            taille = h * rng.uniform(0.076, 0.098)
            couleur, penche = QColor(rng.choice(teintes)), rng.uniform(-14.0, 10.0)
            for xr in _repetitions(x, taille, periode):
                _dessiner_parasol(painter, xr, y, taille, couleur, penche)

        for part in (0.27, 0.985):
            for xr in _repetitions(periode * part, h * 0.06, periode):
                _dessiner_chateau(painter, xr, y_rail * 0.962, h * 0.036)
        self._teinter(painter, periode, h)

    def _peindre_dunes(self, painter, rng, periode, h, y_rail) -> None:
        """Dunes proches, clôture de châtaignier et oyats."""
        onde = _profil(rng, periode, ((h * 1.35, 1.0), (h * 0.55, 0.40)))
        relief = lambda x: y_rail * (0.985 - 0.030 * max(-0.5, onde(x)))
        sable = _melanger(self.couleur_plage, "#E3C78F", 0.45)

        # Ganivelle : piquets serrés, reliés par deux fils
        piquets = round(periode / (h * 0.0135))
        for i in range(piquets):
            x = periode * i / piquets
            if onde(x) < 0.02:
                continue
            haut = h * (0.046 + 0.006 * math.sin(i * 2.4))
            penche = h * 0.004 * math.sin(i * 1.7)
            for xr in _repetitions(x, h * 0.02, periode):
                y = relief(xr) + h * 0.012
                painter.setBrush(_eclaircir(self.couleur_promenade, 0.10 * (i % 3)))
                painter.drawPolygon(
                    QPolygonF(
                        [
                            QPointF(xr, y),
                            QPointF(xr + penche, y - haut),
                            QPointF(xr + penche + h * 0.0042, y - haut * 0.98),
                            QPointF(xr + h * 0.0050, y),
                        ]
                    )
                )
                painter.setBrush(QColor("#6E5B49"))
                for part in (0.32, 0.72):
                    painter.drawRect(
                        QRectF(
                            xr - h * 0.001,
                            y - h * 0.046 * part,
                            h * 0.015,
                            max(0.6, h * 0.0012),
                        )
                    )

        painter.fillPath(
            _chemin_relief(relief, periode, y_rail + 4, h * 0.02),
            _degrade_vertical(
                y_rail * 0.955, y_rail, _eclaircir(sable, 0.24), _assombrir(sable, 0.06)
            ),
        )

        # Oyats, plus nombreux sur les bosses
        touffes = _creer_vignettes(
            painter,
            8,
            h * 0.22,
            h * 0.13,
            lambda p, i: _dessiner_oyats(
                p, rng, 0.0, 0.0, h * (0.062 + 0.006 * i), self.couleur_vegetation
            ),
        )
        for _ in range(self.n_oyats * 3):
            x = rng.uniform(0.0, periode)
            if onde(x) < rng.uniform(-0.6, 0.5):
                continue
            _poser_vignette(
                painter,
                rng.choice(touffes),
                x,
                relief(x) + h * rng.uniform(0.004, 0.018),
                periode,
            )
        self._teinter(painter, periode, h)

    def _peindre_bord_de_voie(self, painter, rng, periode, h, y_rail) -> None:
        """Sable du talus : rides du vent, coquillages, étoiles et oyats."""
        sable = _melanger(self.couleur_plage, "#E3C78F", 0.45)
        painter.fillRect(
            QRectF(0.0, y_rail - h * 0.010, periode, h),
            _degrade_vertical(
                y_rail, h, _eclaircir(sable, 0.12), sable, _assombrir(sable, 0.14)
            ),
        )
        herbes = _creer_vignettes(
            painter,
            6,
            h * 0.11,
            h * 0.065,
            lambda p, i: _dessiner_oyats(
                p, rng, 0.0, 0.0, h * (0.026 + 0.004 * i), self.couleur_vegetation
            ),
        )
        for _ in range(round(periode / (h * 0.075))):
            _poser_vignette(
                painter,
                rng.choice(herbes),
                rng.uniform(0.0, periode),
                y_rail + h * 0.004,
                periode,
            )

        # Sous le ballast
        y_debut = y_rail + min(80.0, h * 0.27)
        if y_debut < h:
            for _ in range(round(periode * (h - y_debut) / (h * h) * 190)):
                x, y = rng.uniform(0.0, periode), rng.uniform(y_debut, h * 1.01)
                demi = h * rng.uniform(0.020, 0.075)
                creux = rng.random() < 0.55
                painter.setBrush(
                    _avec_alpha(
                        _assombrir(sable, 0.24) if creux else _eclaircir(sable, 0.55),
                        rng.randint(60, 120),
                    )
                )
                for xr in _repetitions(x, demi, periode):
                    ride = QPainterPath(QPointF(xr - demi, y))
                    ride.quadTo(QPointF(xr, y - demi * 0.10), QPointF(xr + demi, y))
                    ride.quadTo(QPointF(xr, y - demi * 0.02), QPointF(xr - demi, y))
                    painter.fillPath(ride, painter.brush())

            for _ in range(round(periode / (h * 0.060))):
                x, y = rng.uniform(0.0, periode), rng.uniform(y_debut + h * 0.012, h)
                taille, graine = h * rng.uniform(0.012, 0.021), rng.random()
                for xr in _repetitions(x, taille, periode):
                    _dessiner_coquillage(painter, random.Random(graine), xr, y, taille)
            for _ in range(round(periode / (h * 0.42))):
                _poser_vignette(
                    painter,
                    rng.choice(herbes),
                    rng.uniform(0.0, periode),
                    rng.uniform(y_debut + h * 0.055, h * 1.01),
                    periode,
                )
        self._teinter(painter, periode, h)

    # --------------------------------------------------------------------------
    # Éléments animés
    # --------------------------------------------------------------------------

    def _dessiner_reflets(
        self, painter: QPainter, w: float, h: float, y_rail: float, temps: float
    ) -> None:
        """Éclats du soleil sur l'eau, qui s'allument et s'éteignent."""
        x_soleil = self._position_soleil(w, h, y_rail)[0]

        for reflet in self.reflets:
            eclat = math.sin(temps * reflet["rythme"] + reflet["phase"])
            if eclat <= 0.05:
                continue
            p = reflet["p"]
            y = y_rail * (0.612 + 0.24 * p)
            x = x_soleil + reflet["dx"] * h * (0.10 + 0.26 * p)
            painter.setBrush(QColor(255, 253, 232, round(225 * eclat)))
            painter.drawEllipse(
                QPointF(x, y),
                h * (0.004 + 0.013 * p) * eclat,
                h * (0.0010 + 0.0016 * p),
            )

    def _dessiner_voiliers(
        self,
        painter: QPainter,
        w: float,
        h: float,
        y_rail: float,
        distance: float,
        temps: float,
        proches: bool,
    ) -> None:
        """Voiliers lointains ou proches, bercés par la houle."""
        for voilier in self.voiliers:
            p = voilier["p"]
            if (p > 0.20) != proches:
                continue
            taille = h * (0.040 + 0.19 * p)
            etendue = w + 4 * taille
            x = (
                voilier["x"] * etendue
                - distance * (0.025 + 0.11 * p)
                + temps * voilier["derive"] * h
            ) % etendue - 2 * taille
            phase = temps * 1.1 + voilier["phase"]
            y = y_rail * (0.605 + 0.27 * p) + math.sin(phase) * taille * 0.025
            _dessiner_voilier(
                painter,
                x,
                y,
                taille,
                voilier["voile"],
                2.6 * math.sin(phase * 0.8 + 1.0),
            )

    def _dessiner_mouettes(
        self,
        painter: QPainter,
        w: float,
        h: float,
        y_rail: float,
        distance: float,
        temps: float,
    ) -> None:
        """Mouettes : quelques battements, puis un long vol plané."""
        for mouette in self.mouettes:
            etendue = w + h * 0.2
            x = (
                mouette["x"] * etendue
                - distance * 0.020
                + temps * mouette["derive"] * h
            ) % etendue - h * 0.1
            phase = temps * 0.55 + mouette["phase"]
            plane = 0.5 + 0.5 * math.sin(phase)
            battement = 0.35 * plane + (1 - plane) * math.sin(
                temps * 8.0 + mouette["phase"]
            )
            y = y_rail * mouette["y"] + h * 0.012 * math.sin(phase * 1.6)
            _dessiner_mouette(painter, x, y, h * 0.026 * mouette["taille"], battement)

    # --------------------------------------------------------------------------
    # Dessin principal
    # --------------------------------------------------------------------------

    @staticmethod
    def _balancement(i: int, h: float, temps: float) -> float:
        """Montée et descente du plan `i` : houle au large, écume au bord."""
        if 3 <= i <= 5:
            return math.sin(temps * (1.3 - 0.15 * i) + i * 2.1) * h * 0.0012 * (i - 2)
        if i == 7:
            return (0.5 + 0.5 * math.sin(temps * 0.75 + 2.4)) * h * 0.014
        if i == 8:
            return (0.5 + 0.5 * math.sin(temps * 0.75)) * h * 0.021
        return 0.0

    def _composer(
        self, painter: QPainter, w: float, distance: float, temps: float
    ) -> None:
        """Superpose les plans, du plus lointain au plus proche."""
        _, h, y_rail, ratio = self._cle
        _poser_image(painter, self._ciel, 0.0, 0.0)

        for i, bande in enumerate(self._bandes):
            dy = round(self._balancement(i, h, temps) * ratio) / ratio
            painter.translate(0.0, dy)
            _poser_bande(painter, bande, w, distance, temps)
            painter.translate(0.0, -dy)

            if i == 0 and self.avec_mouettes:
                self._dessiner_mouettes(painter, w, h, y_rail, distance, temps)
            elif i == 3:
                self._dessiner_reflets(painter, w, h, y_rail, temps)
                self._dessiner_voiliers(painter, w, h, y_rail, distance, temps, False)
            elif i == 4:
                self._dessiner_voiliers(painter, w, h, y_rail, distance, temps, True)

    def peindre(
        self,
        painter: QPainter,
        rect_scene: QRectF,
        y_rail: float,
        distance: float = 0.0,
        **kwargs,
    ) -> None:
        """
        Dessine le paysage maritime complet.

        Paramètres
        ----------
        painter :
            QPainter déjà actif.
        rect_scene :
            Rectangle complet de la scène.
        y_rail :
            Ordonnée de roulement des rails.
        distance :
            Distance visuelle parcourue, utilisée pour le défilement lent.
        temps : (dans `kwargs`)
            Temps en secondes, pour les vagues, les voiliers et les mouettes.
            Par défaut, le temps écoulé depuis la création du paysage.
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
