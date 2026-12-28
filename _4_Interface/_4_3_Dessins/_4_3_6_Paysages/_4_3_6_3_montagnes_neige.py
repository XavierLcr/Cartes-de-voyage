################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_6_Paysages                                    #
# 4.3.6.3 – Classe de création d'un paysage de montagne enneigée               #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import math
import random
import time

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


NEIGE = QColor("#FBFCFF")
NEIGE_OMBRE = QColor("#C2D3E8")
LUEUR = QColor("#FFDFA0")


## 2.1 -- Montagnes ------------------------------------------------------------


def _ligne_brisee(
    rng: random.Random, debut: QPointF, fin: QPointF, rudesse: float, niveaux: int = 4
) -> list[QPointF]:
    """Relie deux points par une arête accidentée (déplacement des milieux)."""
    points = [debut, fin]

    for _ in range(niveaux):
        suite = [points[0]]
        for a, b in zip(points, points[1:]):
            suite.append(
                QPointF(
                    (a.x() + b.x()) / 2 + rng.uniform(-0.6, 0.6) * rudesse,
                    (a.y() + b.y()) / 2 + rng.uniform(-1.0, 1.0) * rudesse,
                )
            )
            suite.append(b)
        points = suite
        rudesse *= 0.52

    return points


def _dessiner_montagne(
    painter: QPainter,
    rng: random.Random,
    x: float,
    y: float,
    demi: float,
    hauteur: float,
    voile: QColor,
    brume: float,
    eboulis: int = 9,
) -> None:
    """
    Sommet enneigé, au soleil à gauche et dans l'ombre à droite.

    `voile` et `brume` éclaircissent les massifs lointains.
    """

    def ton(couleur) -> QColor:
        return _melanger(couleur, voile, brume)

    sommet = QPointF(x, y - hauteur)
    gauche = _ligne_brisee(
        rng, sommet, QPointF(x - demi * rng.uniform(0.85, 1.15), y), hauteur * 0.090
    )
    droite = _ligne_brisee(
        rng, sommet, QPointF(x + demi * rng.uniform(0.85, 1.15), y), hauteur * 0.090
    )
    arete = _ligne_brisee(
        rng, sommet, QPointF(x + demi * rng.uniform(-0.10, 0.28), y), hauteur * 0.10
    )

    contour = QPainterPath()
    contour.addPolygon(QPolygonF([*gauche, *reversed(droite)]))
    painter.save()
    painter.setClipPath(contour)

    # Versant éclairé, puis versant à l'ombre
    painter.setBrush(
        _degrade_vertical(
            sommet.y(),
            y,
            ton("#FFF6EE"),
            ton("#F4F5FB"),
            ton("#BFCFE4"),
            ton("#7E99BC"),
        )
    )
    painter.drawPolygon(QPolygonF([*gauche, *reversed(arete)]))
    painter.setBrush(
        _degrade_vertical(sommet.y(), y, ton("#A3BADF"), ton("#7C9ACA"), ton("#4F719F"))
    )
    painter.drawPolygon(QPolygonF([*arete, *reversed(droite)]))

    # Contreforts : facettes accrochées à l'arête centrale
    n = len(arete)
    for _ in range(9):
        i = rng.randint(1, n - 5)
        a, b = arete[i], arete[i + rng.randint(2, 4)]
        t = i / n
        for sens, teinte, alpha in (
            (-1, "#93ACD0", 115),
            (1, "#D5E1F2", 95),
        ):
            if rng.random() < 0.30:
                continue
            bout = QPointF(
                a.x() + sens * demi * rng.uniform(0.18, 0.42) * (0.4 + t),
                b.y() + hauteur * rng.uniform(0.10, 0.26),
            )
            facette = _ligne_brisee(rng, a, bout, hauteur * 0.022, 3)
            painter.setBrush(_avec_alpha(ton(teinte), alpha))
            painter.drawPolygon(QPolygonF([*facette, b]))

    # Rochers à nu : des éboulis serrés, étirés dans le sens de la pente
    for _ in range(eboulis):
        t = rng.uniform(0.14, 0.80)
        sens = rng.choice((-1, 1))
        xe = x + sens * demi * t * rng.uniform(0.10, 0.80)
        ye = y - hauteur * (1 - t) + hauteur * rng.uniform(0.02, 0.10)
        teinte = _avec_alpha(ton("#46608A" if xe > x else "#8296B6"), 150)
        painter.setBrush(teinte)

        for _ in range(rng.randint(4, 8)):
            u = rng.uniform(-1.0, 1.0)
            xr = xe + sens * demi * 0.11 * u
            yr = ye + hauteur * (0.10 * u + rng.uniform(-0.03, 0.03))
            longueur = hauteur * rng.uniform(0.016, 0.050)
            largeur = longueur * rng.uniform(0.16, 0.34)
            dx = sens * longueur * 0.55
            painter.drawPolygon(
                QPolygonF(
                    [
                        QPointF(xr, yr - longueur * 0.5),
                        QPointF(xr + dx * 0.5 + largeur, yr + longueur * 0.1),
                        QPointF(xr + dx, yr + longueur * 0.5),
                        QPointF(xr + dx * 0.3 - largeur * 0.5, yr + longueur * 0.05),
                    ]
                )
            )
    painter.restore()


## 2.2 -- Sapins ---------------------------------------------------------------


def _dessiner_sapin(
    painter: QPainter,
    rng: random.Random,
    x: float,
    y: float,
    taille: float,
    couleur: QColor,
    etages: int = 8,
) -> None:
    """Sapin aux branches chargées de neige, éclairé par la gauche."""
    painter.setBrush(QColor(92, 122, 160, 60))
    painter.drawEllipse(QPointF(x + taille * 0.09, y), taille * 0.24, taille * 0.030)
    painter.setBrush(QColor("#5B4638"))
    painter.drawRect(
        QRectF(x - taille * 0.017, y - taille * 0.13, taille * 0.034, taille * 0.13)
    )
    elancement = rng.uniform(0.20, 0.26)
    n = 4

    for i in range(etages):
        t = i / etages
        y_bas = y - taille * (0.07 + 0.83 * t)
        y_haut = max(y - taille, y_bas - taille * (0.30 - 0.10 * t))
        y_ombre = y_bas - taille * 0.10 * (1 - 0.5 * t)
        demi = taille * elancement * (1 - t) ** 0.85 + taille * 0.014
        sommet = QPointF(x, y_haut)

        for sens, sombre, clair, neige in (
            (1, _assombrir(couleur, 0.52), _assombrir(couleur, 0.14), NEIGE_OMBRE),
            (-1, _assombrir(couleur, 0.40), _eclaircir(couleur, 0.14), NEIGE),
        ):
            pointes = [
                (k / n, taille * 0.030 * k / n * rng.uniform(0.6, 1.3))
                for k in range(n, 0, -1)
            ]
            branche = []
            for u, retombee in pointes:
                branche.append(QPointF(x + sens * demi * u, y_bas + retombee))
                branche.append(
                    QPointF(x + sens * demi * (u - 0.13), y_bas - taille * 0.010)
                )
            painter.setBrush(
                _degrade_vertical(y_ombre, y_bas + taille * 0.01, sombre, clair)
            )
            painter.drawPolygon(
                QPolygonF([sommet, *branche, QPointF(x, y_bas + taille * 0.012)])
            )

            # Coussins de neige, plus ou moins épais selon la branche
            painter.setBrush(neige)
            for u, retombee in pointes:
                if rng.random() < 0.16:
                    continue
                dedans = max(0.0, u - rng.uniform(0.20, 0.34))
                epais = taille * rng.uniform(0.020, 0.040)
                bout = QPointF(x + sens * demi * (u - 0.02), y_bas + retombee * 0.75)
                pied = QPointF(x + sens * demi * dedans, y_bas - taille * 0.030)
                coussin = QPainterPath(bout)
                coussin.quadTo(
                    QPointF((bout.x() + pied.x()) / 2, y_bas - epais * 1.9), pied
                )
                coussin.quadTo(
                    QPointF((bout.x() + pied.x()) / 2, y_bas - epais * 0.25), bout
                )
                painter.drawPath(coussin)

    # Cime blanche
    for sens, neige in ((1, NEIGE_OMBRE), (-1, NEIGE)):
        painter.setBrush(neige)
        painter.drawPolygon(
            QPolygonF(
                [
                    QPointF(x, y - taille),
                    QPointF(x + sens * taille * 0.030, y - taille * 0.915),
                    QPointF(x + sens * taille * 0.012, y - taille * 0.925),
                    QPointF(x, y - taille * 0.895),
                ]
            )
        )


## 2.3 -- Village --------------------------------------------------------------


def _dessiner_chalet(
    painter: QPainter, rng: random.Random, x: float, y: float, taille: float
) -> None:
    """Chalet de bois aux fenêtres allumées, sous un épais manteau de neige."""
    bois = _melanger("#8A5A38", "#A9744A", rng.random())
    demi, mur = taille * 0.56, taille * 0.52
    faite = taille * 0.44

    # Soubassement de pierre, façade et pignon
    painter.setBrush(QColor("#A9A39B"))
    painter.drawRect(QRectF(x - demi, y - taille * 0.17, demi * 2, taille * 0.17))
    painter.setBrush(
        _degrade_vertical(
            y - mur - faite, y - taille * 0.16, _assombrir(bois, 0.30), bois
        )
    )
    painter.drawPolygon(
        QPolygonF(
            [
                QPointF(x - demi, y - taille * 0.16),
                QPointF(x - demi, y - mur),
                QPointF(x, y - mur - faite),
                QPointF(x + demi, y - mur),
                QPointF(x + demi, y - taille * 0.16),
            ]
        )
    )
    painter.setPen(
        QPen(_avec_alpha(_assombrir(bois, 0.5), 90), max(0.5, taille * 0.012))
    )
    for k in range(1, 6):
        yb = y - taille * (0.16 + 0.075 * k)
        painter.drawLine(QPointF(x - demi, yb), QPointF(x + demi, yb))
    painter.setPen(Qt.PenStyle.NoPen)

    # Fenêtres allumées et leur halo
    for fx, fy, fl, fh in (
        (-0.34, 0.50, 0.17, 0.17),
        (0.00, 0.50, 0.17, 0.17),
        (0.34, 0.50, 0.17, 0.17),
        (0.00, 0.80, 0.15, 0.14),
    ):
        centre = QPointF(x + fx * taille, y - fy * taille + fh * taille / 2)
        halo = QRadialGradient(centre, taille * 0.22)
        halo.setColorAt(0.0, QColor(255, 214, 130, 120))
        halo.setColorAt(1.0, QColor(255, 214, 130, 0))
        painter.setBrush(QBrush(halo))
        painter.drawEllipse(centre, taille * 0.22, taille * 0.22)
        cadre = QRectF(
            centre.x() - fl * taille / 2,
            centre.y() - fh * taille / 2,
            fl * taille,
            fh * taille,
        )
        painter.setBrush(_assombrir(bois, 0.45))
        painter.drawRect(
            cadre.adjusted(-taille * 0.02, -taille * 0.02, taille * 0.02, taille * 0.02)
        )
        painter.setBrush(LUEUR)
        painter.drawRect(cadre)
        painter.setBrush(_assombrir(bois, 0.45))
        painter.drawRect(
            QRectF(
                centre.x() - taille * 0.008, cadre.top(), taille * 0.016, cadre.height()
            )
        )

    # Balcon et porte
    painter.setBrush(_assombrir(bois, 0.35))
    painter.drawRect(QRectF(x - demi, y - taille * 0.31, demi * 2, taille * 0.035))
    for k in range(13):
        painter.drawRect(
            QRectF(
                x - demi + demi * 2 * k / 12.4,
                y - taille * 0.31,
                taille * 0.018,
                taille * 0.12,
            )
        )
    painter.drawRect(QRectF(x - demi, y - taille * 0.20, demi * 2, taille * 0.03))
    painter.setBrush(QColor("#5E3C27"))
    painter.drawRect(
        QRectF(x - taille * 0.07, y - taille * 0.17, taille * 0.14, taille * 0.17)
    )

    # Cheminée puis toit débordant, sous la neige
    painter.setBrush(QColor("#8E857D"))
    painter.drawRect(
        QRectF(x + taille * 0.20, y - mur - faite * 1.02, taille * 0.12, faite * 0.62)
    )
    painter.setBrush(NEIGE)
    painter.drawRoundedRect(
        QRectF(x + taille * 0.18, y - mur - faite * 1.12, taille * 0.16, taille * 0.06),
        taille * 0.03,
        taille * 0.03,
    )
    painter.setBrush(Qt.BrushStyle.NoBrush)
    for epaisseur, dy, couleur in (
        (0.050, 0.030, _assombrir(bois, 0.50)),
        (0.095, -0.028, NEIGE_OMBRE),
        (0.070, -0.045, NEIGE),
    ):
        painter.setPen(
            QPen(
                couleur,
                taille * epaisseur,
                Qt.PenStyle.SolidLine,
                Qt.PenCapStyle.RoundCap,
                Qt.PenJoinStyle.RoundJoin,
            )
        )
        painter.drawPolyline(
            QPolygonF(
                [
                    QPointF(x - demi * 1.24, y - mur + faite * 0.24 + dy * taille),
                    QPointF(x, y - mur - faite + dy * taille),
                    QPointF(x + demi * 1.24, y - mur + faite * 0.24 + dy * taille),
                ]
            )
        )
    painter.setPen(Qt.PenStyle.NoPen)


def _dessiner_eglise(painter: QPainter, x: float, y: float, taille: float) -> None:
    """Église de montagne au clocher à bulbe."""
    mur = QColor("#F0DDBE")

    # Nef sous la neige
    painter.setBrush(_assombrir(mur, 0.10))
    painter.drawRect(QRectF(x, y - taille * 0.50, taille * 0.95, taille * 0.50))
    painter.setBrush(
        _degrade_vertical(y - taille * 0.85, y - taille * 0.46, NEIGE, NEIGE_OMBRE)
    )
    painter.drawPolygon(
        QPolygonF(
            [
                QPointF(x - taille * 0.05, y - taille * 0.46),
                QPointF(x + taille * 0.05, y - taille * 0.84),
                QPointF(x + taille * 0.90, y - taille * 0.84),
                QPointF(x + taille * 1.02, y - taille * 0.46),
            ]
        )
    )
    painter.setBrush(LUEUR)
    for i in range(3):
        painter.drawRoundedRect(
            QRectF(
                x + taille * (0.24 + 0.24 * i),
                y - taille * 0.38,
                taille * 0.09,
                taille * 0.24,
            ),
            taille * 0.045,
            taille * 0.045,
        )

    # Clocher, horloge et bulbe
    degrade = QLinearGradient(x - taille * 0.27, 0.0, x + taille * 0.09, 0.0)
    degrade.setColorAt(0.0, QColor("#FFFAF0"))
    degrade.setColorAt(1.0, _assombrir(mur, 0.18))
    painter.setBrush(QBrush(degrade))
    painter.drawRect(
        QRectF(x - taille * 0.27, y - taille * 1.18, taille * 0.36, taille * 1.18)
    )
    painter.setBrush(QColor("#5B6B80"))
    painter.drawEllipse(
        QPointF(x - taille * 0.09, y - taille * 1.00), taille * 0.085, taille * 0.085
    )
    painter.setBrush(QColor("#FFF7E4"))
    painter.drawEllipse(
        QPointF(x - taille * 0.09, y - taille * 1.00), taille * 0.062, taille * 0.062
    )

    axe = x - taille * 0.09
    bulbe = QPainterPath(QPointF(axe - taille * 0.21, y - taille * 1.16))
    bulbe.cubicTo(
        QPointF(axe - taille * 0.34, y - taille * 1.42),
        QPointF(axe - taille * 0.06, y - taille * 1.48),
        QPointF(axe, y - taille * 1.86),
    )
    bulbe.cubicTo(
        QPointF(axe + taille * 0.06, y - taille * 1.48),
        QPointF(axe + taille * 0.34, y - taille * 1.42),
        QPointF(axe + taille * 0.21, y - taille * 1.16),
    )
    bulbe.closeSubpath()
    painter.fillPath(bulbe, QColor("#7C4338"))
    painter.save()
    painter.setClipPath(bulbe)
    painter.setBrush(NEIGE)
    painter.drawEllipse(
        QPointF(axe - taille * 0.14, y - taille * 1.44), taille * 0.16, taille * 0.13
    )
    painter.restore()
    painter.setPen(QPen(QColor("#B98E4C"), max(0.8, taille * 0.022)))
    painter.drawLine(QPointF(axe, y - taille * 1.84), QPointF(axe, y - taille * 2.02))
    painter.drawLine(
        QPointF(axe - taille * 0.05, y - taille * 1.95),
        QPointF(axe + taille * 0.05, y - taille * 1.95),
    )
    painter.setPen(Qt.PenStyle.NoPen)


def _dessiner_cabine(painter: QPainter, x: float, y: float, taille: float) -> None:
    """Cabine rouge suspendue à son câble, en (x, y)."""
    painter.setPen(QPen(QColor("#48515E"), max(0.8, taille * 0.07)))
    painter.drawLine(QPointF(x, y), QPointF(x, y + taille * 0.42))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor("#C93A34"))
    painter.drawRoundedRect(
        QRectF(x - taille * 0.42, y + taille * 0.40, taille * 0.84, taille * 0.78),
        taille * 0.16,
        taille * 0.16,
    )
    painter.setBrush(QColor("#CFE4F2"))
    for dx in (-0.33, 0.03):
        painter.drawRoundedRect(
            QRectF(x + dx * taille, y + taille * 0.52, taille * 0.30, taille * 0.30),
            taille * 0.06,
            taille * 0.06,
        )
    painter.setBrush(NEIGE)
    painter.drawRoundedRect(
        QRectF(x - taille * 0.40, y + taille * 0.34, taille * 0.80, taille * 0.13),
        taille * 0.06,
        taille * 0.06,
    )


## 2.4 -- Premier plan ---------------------------------------------------------


def _dessiner_bonhomme(painter: QPainter, x: float, y: float, taille: float) -> None:
    """Bonhomme de neige avec écharpe, chapeau et bras de bois."""
    painter.setBrush(QColor(92, 122, 160, 70))
    painter.drawEllipse(QPointF(x + taille * 0.08, y), taille * 0.36, taille * 0.05)
    painter.setPen(
        QPen(
            QColor("#6B4A34"),
            taille * 0.025,
            Qt.PenStyle.SolidLine,
            Qt.PenCapStyle.RoundCap,
        )
    )
    for s in (-1, 1):
        painter.drawLine(
            QPointF(x + s * taille * 0.15, y - taille * 0.48),
            QPointF(x + s * taille * 0.40, y - taille * 0.64),
        )
        painter.drawLine(
            QPointF(x + s * taille * 0.33, y - taille * 0.595),
            QPointF(x + s * taille * 0.35, y - taille * 0.70),
        )
    painter.setPen(Qt.PenStyle.NoPen)

    for dy, r in ((0.20, 0.25), (0.50, 0.185), (0.76, 0.135)):
        boule = QRadialGradient(
            QPointF(x - r * taille * 0.4, y - (dy + r * 0.4) * taille), r * taille * 1.7
        )
        boule.setColorAt(0.0, QColor("#FFFFFF"))
        boule.setColorAt(0.55, QColor("#F1F6FC"))
        boule.setColorAt(1.0, QColor("#A9C0DC"))
        painter.setBrush(QBrush(boule))
        painter.drawEllipse(QPointF(x, y - dy * taille), r * taille, r * taille * 0.95)

    painter.setBrush(QColor("#2F3742"))
    for dx, dy, r in (
        (-0.045, 0.79, 0.016),
        (0.045, 0.79, 0.016),
        (0.0, 0.55, 0.018),
        (0.0, 0.46, 0.018),
    ):
        painter.drawEllipse(
            QPointF(x + dx * taille, y - dy * taille), r * taille, r * taille
        )
    painter.setBrush(QColor("#E98433"))
    painter.drawPolygon(
        QPolygonF(
            [
                QPointF(x, y - taille * 0.77),
                QPointF(x + taille * 0.13, y - taille * 0.735),
                QPointF(x, y - taille * 0.725),
            ]
        )
    )
    painter.setBrush(QColor("#C93A34"))
    painter.drawRoundedRect(
        QRectF(x - taille * 0.13, y - taille * 0.665, taille * 0.26, taille * 0.06),
        taille * 0.03,
        taille * 0.03,
    )
    painter.drawRect(
        QRectF(x + taille * 0.05, y - taille * 0.63, taille * 0.055, taille * 0.17)
    )
    painter.setBrush(QColor("#39424F"))
    painter.drawRoundedRect(
        QRectF(x - taille * 0.16, y - taille * 0.89, taille * 0.32, taille * 0.035),
        taille * 0.015,
        taille * 0.015,
    )
    painter.drawRect(
        QRectF(x - taille * 0.10, y - taille * 1.06, taille * 0.20, taille * 0.18)
    )


def _dessiner_rocher(
    painter: QPainter, rng: random.Random, x: float, y: float, taille: float
) -> None:
    """Rocher coiffé de neige."""
    painter.setBrush(QColor("#7E8CA0"))
    painter.drawPolygon(
        QPolygonF(
            [
                QPointF(x - taille * 0.52, y),
                QPointF(x - taille * 0.40, y - taille * 0.34),
                QPointF(x + taille * 0.05, y - taille * rng.uniform(0.46, 0.58)),
                QPointF(x + taille * 0.42, y - taille * 0.30),
                QPointF(x + taille * 0.55, y),
            ]
        )
    )
    painter.setBrush(QColor("#5F6D82"))
    painter.drawPolygon(
        QPolygonF(
            [
                QPointF(x + taille * 0.05, y - taille * 0.42),
                QPointF(x + taille * 0.42, y - taille * 0.30),
                QPointF(x + taille * 0.55, y),
                QPointF(x + taille * 0.14, y),
            ]
        )
    )
    neige = QPainterPath(QPointF(x - taille * 0.50, y - taille * 0.27))
    neige.cubicTo(
        QPointF(x - taille * 0.35, y - taille * 0.62),
        QPointF(x + taille * 0.25, y - taille * 0.80),
        QPointF(x + taille * 0.50, y - taille * 0.24),
    )
    neige.quadTo(
        QPointF(x + taille * 0.25, y - taille * 0.40),
        QPointF(x + taille * 0.08, y - taille * 0.28),
    )
    neige.quadTo(
        QPointF(x - taille * 0.20, y - taille * 0.42),
        QPointF(x - taille * 0.50, y - taille * 0.27),
    )
    painter.fillPath(neige, NEIGE)


# 3 -- Classe de paysage -------------------------------------------------------


class PaysageMontagneEnneigee:
    """
    Paysage de haute montagne sous la neige.

    Le décor contient :
        - un ciel d'hiver, rosé près de l'horizon ;
        - plusieurs chaînes de montagnes aux versants éclairés et ombrés ;
        - des collines plantées de sapins et une télécabine en marche ;
        - un village de chalets aux cheminées fumantes ;
        - un premier plan de grands sapins, avec son bonhomme de neige ;
        - éventuellement des flocons animés.

    Chaque plan est peint une seule fois, sur une bande qui se répète sans
    raccord et défile à sa propre vitesse derrière le train. Les flocons, la
    fumée et les cabines bougent aussi quand le train est à l'arrêt.
    """

    def __init__(
        self,
        graine: int = 84,
        neige_active: bool = True,
        intensite_neige: float = 1.0,
        n_couches_montagnes: int = 3,
        n_sapins: int = 18,
        avec_brume: bool = True,
    ):
        self.graine = graine
        self.neige_active = neige_active
        self.intensite_neige = max(0.0, float(intensite_neige))
        self.n_couches_montagnes = max(2, int(n_couches_montagnes))
        self.n_sapins = max(0, int(n_sapins))
        self.avec_brume = avec_brume

        self.couleur_ciel_haut = QColor("#6C9CCB")
        self.couleur_ciel_bas = QColor("#FBE7DC")
        self.couleur_sapin = QColor("#3B6F5F")

        self.flocons = self._generer_flocons()

        self._horloge = time.monotonic()
        self._cle = None
        self._ciel = None
        self._plans = []
        self._bandes = []
        self._cable = None
        self._cheminees = []

    def _generer_flocons(self) -> list[dict]:
        """Pré-génère les particules de neige, des plus lointaines aux proches."""
        rng = random.Random(self.graine + 7007)
        flocons = []

        for _ in range(int(90 + 70 * self.intensite_neige)):
            proximite = rng.random() ** 1.6
            flocons.append(
                {
                    "x": rng.random(),
                    "y": rng.random(),
                    "rayon": 0.0014 + 0.0036 * proximite,
                    "vitesse": 0.055 + 0.085 * proximite,
                    "defilement": 0.035 + 0.22 * proximite,
                    "phase": rng.uniform(0.0, math.tau),
                    "alpha": round(125 + 110 * proximite),
                }
            )

        return sorted(flocons, key=lambda f: f["rayon"])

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
        self._cheminees = []
        self._plans = [
            bande(self._peindre_chaines_lointaines, 1.8, r * 0.10, r * 0.85, 0.007),
            bande(self._peindre_chaine_proche, 2.0, r * 0.10, r * 0.90, 0.018),
            bande(self._peindre_forets, 2.4, r * 0.42, r * 0.96, 0.048),
            bande(self._peindre_village, 2.8, r * 0.46, r + 2, 0.095),
            bande(self._peindre_premier_plan, 3.0, r * 0.34, r + 2, 0.20),
            bande(self._peindre_bord_de_voie, 2.4, r - h * 0.05, h, 1.0),
        ]

    def _creer_ciel(self, w: float, h: float, y_rail: float, ratio: float) -> QImage:
        """Peint le ciel, immobile."""
        image = QImage(
            math.ceil(w * ratio), math.ceil(h * ratio), QImage.Format.Format_RGB32
        )
        image.setDevicePixelRatio(ratio)
        scene = QRectF(0.0, 0.0, w + 1, h + 1)

        painter = QPainter(image)
        painter.fillRect(
            scene,
            _degrade_vertical(
                0.0,
                y_rail * 0.66,
                self.couleur_ciel_haut,
                "#B4CFE8",
                self.couleur_ciel_bas,
            ),
        )

        # Soleil bas, voilé par la neige
        lueur = QRadialGradient(QPointF(w * 0.20, y_rail * 0.34), h * 0.60)
        lueur.setColorAt(0.0, QColor(255, 246, 232, 215))
        lueur.setColorAt(0.35, QColor(255, 236, 218, 95))
        lueur.setColorAt(1.0, QColor(255, 236, 218, 0))
        painter.fillRect(scene, QBrush(lueur))
        painter.end()
        return image

    # --------------------------------------------------------------------------
    # Montagnes
    # --------------------------------------------------------------------------

    def _voiler(
        self, painter: QPainter, periode: float, y_haut: float, y_bas: float, alpha: int
    ) -> None:
        """Noie de brume le bas de ce qui est déjà peint sur la bande."""
        if not self.avec_brume:
            return

        painter.save()
        painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceAtop)
        painter.fillRect(
            QRectF(0.0, y_haut, periode, y_bas - y_haut + 1),
            _degrade_vertical(
                y_haut, y_bas, QColor(238, 240, 248, 0), QColor(238, 240, 248, alpha)
            ),
        )
        painter.restore()

    def _peindre_chaine(
        self,
        painter: QPainter,
        rng: random.Random,
        periode: float,
        y_bas: float,
        hauteur: float,
        pas: float,
        brume: float,
    ) -> None:
        """Chaîne de sommets : les plus hauts derrière, les plus bas devant."""
        n = max(3, round(periode / pas))
        voile = _melanger("#C3D3E8", self.couleur_ciel_bas, 0.35)
        sommets = []

        for i in range(n):
            taille = hauteur * (
                rng.uniform(0.82, 1.0) if i % 2 else rng.uniform(0.52, 0.74)
            )
            sommets.append(
                (
                    taille,
                    periode * (i + rng.uniform(-0.22, 0.22)) / n,
                    taille * rng.uniform(1.00, 1.30),
                    rng.random(),
                )
            )

        for taille, x, demi, graine in sorted(sommets, reverse=True):
            for xr in _repetitions(x, demi * 1.25, periode):
                _dessiner_montagne(
                    painter,
                    random.Random(graine),
                    xr,
                    y_bas,
                    demi,
                    taille,
                    voile,
                    brume,
                    3 if brume > 0.3 else 10,
                )

    def _peindre_chaines_lointaines(self, painter, rng, periode, h, y_rail) -> None:
        """Toutes les chaînes sauf la plus proche."""
        n = self.n_couches_montagnes - 1

        for i in range(n):
            t = (i + 1) / n
            y_bas = y_rail * 0.85
            self._peindre_chaine(
                painter,
                rng,
                periode,
                y_bas,
                y_rail * (0.62 - 0.06 * t),
                h * (0.34 + 0.05 * t),
                0.80 - 0.26 * t,
            )
            self._voiler(painter, periode, y_rail * 0.40, y_rail * 0.72, 165)

    def _peindre_chaine_proche(self, painter, rng, periode, h, y_rail) -> None:
        """Grands sommets, juste derrière les forêts."""
        self._peindre_chaine(
            painter, rng, periode, y_rail * 0.90, y_rail * 0.64, h * 0.42, 0.10
        )
        self._voiler(painter, periode, y_rail * 0.50, y_rail * 0.80, 205)

    # --------------------------------------------------------------------------
    # Forêts et village
    # --------------------------------------------------------------------------

    def _y_cable(self, x: float) -> float:
        """Altitude du câble de la télécabine à l'abscisse x de la bande."""
        pas, y, fleche = self._cable
        t = (x / pas) % 1.0
        return y + 4 * fleche * t * (1 - t)

    def _peindre_forets(self, painter, rng, periode, h, y_rail) -> None:
        """Collines boisées et pylônes de la télécabine."""
        n = max(2, round(periode / (h * 0.92)))
        self._cable = (periode / n, y_rail * 0.545, h * 0.026)

        # Pylônes et câble
        for i in range(-1, n + 1):
            x = i * periode / n
            painter.setPen(QPen(QColor("#5C6877"), max(1.0, h * 0.006)))
            painter.drawLine(QPointF(x, y_rail * 0.80), QPointF(x, y_rail * 0.538))
            painter.drawLine(
                QPointF(x - h * 0.020, y_rail * 0.543),
                QPointF(x + h * 0.020, y_rail * 0.543),
            )
            painter.setPen(QPen(QColor(62, 72, 86, 210), max(0.8, h * 0.0018)))
            painter.drawPolyline(
                QPolygonF(
                    [
                        QPointF(
                            x + periode / n * k / 16,
                            self._y_cable(periode / n * k / 16 % (periode / n)),
                        )
                        for k in range(17)
                    ]
                )
            )
        painter.setPen(Qt.PenStyle.NoPen)

        for couche, (y, brume) in enumerate(((0.690, 0.34), (0.765, 0.14))):
            onde = _profil(rng, periode, ((h * 1.3, 1.0), (h * 0.52, 0.40)))
            relief = lambda x: y_rail * (y - 0.036 * onde(x))
            painter.fillPath(
                _chemin_relief(relief, periode, y_rail * 0.96, h * 0.03),
                _degrade_vertical(
                    y_rail * (y - 0.04),
                    y_rail * (y + 0.13),
                    _melanger(NEIGE, "#DCE7F5", 0.3),
                    _melanger(NEIGE_OMBRE, "#FFFFFF", 0.35),
                ),
            )

            teinte = _melanger(self.couleur_sapin, "#C4D3E4", brume)
            t_max = h * (0.062 + 0.024 * couche)

            def sapin(p, i):
                _dessiner_sapin(p, rng, 0.0, 0.0, t_max * (0.62 + 0.042 * i), teinte, 5)

            sapins = _creer_vignettes(painter, 10, t_max * 0.72, t_max * 1.15, sapin)

            # Bois denses, coupés de clairières et de pistes
            bois = _profil(rng, periode, ((h * 0.80, 1.0), (h * 0.33, 0.6)))
            places = []
            for _ in range(round(periode / h * 62)):
                x, v = rng.uniform(0.0, periode), rng.random()
                if bois(x + v * h * 0.12) > -0.18:
                    places.append((relief(x) + h * (0.006 + 0.070 * v), x))
            for yp, x in sorted(places):
                _poser_vignette(painter, rng.choice(sapins), x, yp, periode)

            self._voiler(
                painter, periode, y_rail * (y - 0.02), y_rail * (y + 0.12), 150
            )

    def _peindre_village(self, painter, rng, periode, h, y_rail) -> None:
        """Village de chalets autour de son église."""
        onde = _profil(rng, periode, ((h * 1.6, 1.0), (h * 0.7, 0.35)))
        relief = lambda x: y_rail * (0.845 - 0.026 * onde(x))
        x_village = periode * rng.uniform(0.28, 0.40)
        etendue = h * 1.05

        t_max = h * 0.165
        sapins = _creer_vignettes(
            painter,
            9,
            t_max * 0.72,
            t_max * 1.15,
            lambda p, i: _dessiner_sapin(
                p, rng, 0.0, 0.0, t_max * (0.55 + 0.05 * i), self.couleur_sapin, 7
            ),
        )

        def boiser(n, x0, x1, dy0, dy1):
            places = sorted(
                (rng.uniform(dy0, dy1) * h, rng.uniform(x0, x1)) for _ in range(n)
            )
            for dy, x in places:
                _poser_vignette(
                    painter, rng.choice(sapins), x % periode, relief(x) + dy, periode
                )

        # Sapins derrière la crête, puis la pente neigeuse
        boiser(round(self.n_sapins * 0.9), 0.0, periode, 0.000, 0.012)
        painter.fillPath(
            _chemin_relief(relief, periode, y_rail + 4, h * 0.03),
            _degrade_vertical(y_rail * 0.81, y_rail, NEIGE, "#E9F0FA", "#C9D8EB"),
        )

        maisons = [(0.004, x_village, None, h * 0.100)]
        for k in range(7):
            t = k / 6 - 0.5
            if abs(t) < 0.10:
                t += 0.12
            maisons.append(
                (
                    rng.uniform(0.010, 0.050),
                    x_village + t * etendue,
                    rng.random(),
                    h * rng.uniform(0.066, 0.086),
                )
            )
        for dy, x, graine, taille in sorted(maisons, key=lambda m: m[0]):
            for xr in _repetitions(x, taille * 2.2, periode):
                y = relief(xr) + dy * h
                painter.setBrush(QColor(120, 148, 184, 85))
                painter.drawEllipse(
                    QPointF(xr + taille * 0.22, y), taille * 0.95, taille * 0.085
                )
                if graine is None:
                    _dessiner_eglise(painter, xr, y, taille)
                else:
                    _dessiner_chalet(painter, random.Random(graine), xr, y, taille)
            if graine is not None:
                y = relief(x) + dy * h
                self._cheminees.append((x + taille * 0.26, y - taille * 1.02, taille))

        boiser(
            round(self.n_sapins * 0.5),
            x_village + etendue * 0.60,
            x_village + periode - etendue * 0.60,
            0.018,
            0.055,
        )

    # --------------------------------------------------------------------------
    # Premier plan
    # --------------------------------------------------------------------------

    def _peindre_premier_plan(self, painter, rng, periode, h, y_rail) -> None:
        """Congères, clôture, grands sapins et bonhomme de neige."""
        onde = _profil(rng, periode, ((h * 0.9, 1.0), (h * 0.37, 0.45)))
        relief = lambda x: y_rail * (0.942 - 0.016 * onde(x))

        # Clôture à demi enfouie
        for i in range(round(periode / (h * 0.10))):
            x = i * periode / round(periode / (h * 0.10))
            for xr in _repetitions(x, h * 0.06, periode):
                y = relief(xr)
                painter.setBrush(QColor("#7C5E48"))
                painter.drawRect(
                    QRectF(xr - h * 0.005, y - h * 0.040, h * 0.010, h * 0.060)
                )
                painter.setBrush(NEIGE)
                painter.drawRoundedRect(
                    QRectF(xr - h * 0.0075, y - h * 0.046, h * 0.015, h * 0.010),
                    h * 0.005,
                    h * 0.005,
                )
        for dy, epaisseur, couleur in (
            (0.026, 0.0055, QColor("#8C6C52")),
            (0.0295, 0.0034, NEIGE),
        ):
            painter.setPen(QPen(couleur, h * epaisseur))
            painter.drawPolyline(
                QPolygonF(
                    [
                        QPointF(periode * k / 90, relief(periode * k / 90) - h * dy)
                        for k in range(-1, 92)
                    ]
                )
            )
        painter.setPen(Qt.PenStyle.NoPen)

        painter.fillPath(
            _chemin_relief(relief, periode, y_rail + 4, h * 0.02),
            _degrade_vertical(y_rail * 0.925, y_rail, "#FFFFFF", "#EDF3FB", "#D3E0F0"),
        )

        # Grands sapins, par petits groupes
        t_max = h * 0.40
        n = max(1, round(self.n_sapins * 0.30))
        sapins = _creer_vignettes(
            painter,
            min(7, n + 2),
            t_max * 0.72,
            t_max * 1.15,
            lambda p, i: _dessiner_sapin(
                p, rng, 0.0, 0.0, t_max * (0.52 + 0.08 * i), self.couleur_sapin, 9
            ),
        )
        occupees = []
        if self.n_sapins:
            for i in range(n):
                x = periode * (i + rng.uniform(0.25, 0.65)) / n
                for k in range(rng.choice((1, 2, 2, 3))):
                    xa = (x + h * 0.13 * k) % periode
                    occupees.append(xa)
                    _poser_vignette(
                        painter,
                        rng.choice(sapins),
                        xa,
                        y_rail * rng.uniform(0.955, 0.985),
                        periode,
                    )

        # Bonhomme de neige, à l'endroit le plus dégagé, et rochers
        x = max(
            (periode * k / 40 for k in range(12, 34)),
            key=lambda c: min((abs(c - xa) for xa in occupees), default=0.0),
        )
        for xr in _repetitions(x, h * 0.1, periode):
            _dessiner_bonhomme(painter, xr, y_rail * 0.985, h * 0.105)
        for _ in range(5):
            x, taille = rng.uniform(0.0, periode), h * rng.uniform(0.030, 0.055)
            graine = rng.random()
            for xr in _repetitions(x, taille, periode):
                _dessiner_rocher(
                    painter, random.Random(graine), xr, y_rail * 0.99, taille
                )

    def _peindre_bord_de_voie(self, painter, rng, periode, h, y_rail) -> None:
        """Neige du talus : congères, herbes sèches et traces d'animaux."""
        bord = _profil(rng, periode, ((h * 0.30, 1.0), (h * 0.11, 0.5)))
        painter.fillPath(
            _chemin_relief(
                lambda x: y_rail - h * (0.014 + 0.007 * bord(x)),
                periode,
                h + 2,
                h * 0.012,
            ),
            _degrade_vertical(y_rail, h, "#F2F6FC", "#FBFCFE", "#DCE7F4"),
        )

        def herbe(x, y, t):
            brins = [(rng.uniform(-0.6, 0.6), rng.uniform(0.5, 1.0)) for _ in range(9)]
            painter.setPen(QPen(QColor("#A98F62"), max(0.6, h * 0.0013)))
            for xr in _repetitions(x, t, periode):
                for dx, haut in brins:
                    painter.drawLine(
                        QPointF(xr + dx * t * 0.25, y),
                        QPointF(xr + dx * t, y - haut * t),
                    )
            painter.setPen(Qt.PenStyle.NoPen)

        for _ in range(round(periode / (h * 0.16))):
            herbe(
                rng.uniform(0.0, periode),
                y_rail + h * 0.002,
                h * rng.uniform(0.020, 0.036),
            )

        # Sous le ballast
        y_debut = y_rail + min(80.0, h * 0.27)
        if y_debut >= h:
            return

        # Ondulations de la neige : un creux bleuté sous chaque bosse claire
        for _ in range(round(periode / (h * 0.20)) * 2):
            x, y = rng.uniform(0.0, periode), rng.uniform(y_debut, h * 1.02)
            largeur, epais = h * rng.uniform(0.10, 0.26), h * rng.uniform(0.010, 0.022)
            for xr in _repetitions(x, largeur, periode):
                for dy, couleur in ((epais * 0.55, "#B9CDE6"), (0.0, "#FFFFFF")):
                    halo = QRadialGradient(QPointF(0.0, 0.0), 1.0)
                    halo.setColorAt(0.0, _avec_alpha(couleur, 190))
                    halo.setColorAt(1.0, _avec_alpha(couleur, 0))
                    painter.save()
                    painter.translate(xr, y + dy)
                    painter.scale(largeur, epais)
                    painter.setBrush(QBrush(halo))
                    painter.drawEllipse(QPointF(0.0, 0.0), 1.0, 1.0)
                    painter.restore()

        # Traces d'un lièvre
        trace = _profil(rng, periode, ((h * 1.2, 1.0), (h * 0.5, 0.4)))
        milieu = (y_debut + h) / 2
        painter.setBrush(QColor("#A9C0DD"))
        n = round(periode / (h * 0.075))
        for i in range(n):
            x = periode * i / n
            y = milieu + (h - y_debut) * 0.26 * trace(x)
            for xr in _repetitions(x, h * 0.03, periode):
                for dx, dy, r in (
                    (0.0, -0.004, 1.0),
                    (0.0, 0.005, 1.0),
                    (-0.016, 0.0, 0.7),
                    (-0.025, 0.001, 0.7),
                ):
                    painter.drawEllipse(
                        QPointF(xr + dx * h, y + dy * h), h * 0.0048 * r, h * 0.0024 * r
                    )

        for _ in range(round(periode / (h * 0.24))):
            x, y = rng.uniform(0.0, periode), rng.uniform(y_debut + h * 0.045, h * 1.02)
            if rng.random() < 0.45:
                taille, graine = h * rng.uniform(0.020, 0.038), rng.random()
                for xr in _repetitions(x, taille, periode):
                    _dessiner_rocher(painter, random.Random(graine), xr, y, taille)
            else:
                herbe(x, y, h * rng.uniform(0.018, 0.030))

    # --------------------------------------------------------------------------
    # Éléments animés
    # --------------------------------------------------------------------------

    def _dessiner_cabines(
        self,
        painter: QPainter,
        w: float,
        h: float,
        x0: float,
        periode: float,
        temps: float,
    ) -> None:
        """Cabines glissant le long de leur câble."""
        pas = self._cable[0] / 2
        n = round(periode / pas)

        for i in range(n):
            x = (i * pas + temps * h * 0.022) % periode
            for k in range(2):
                xe = x0 + x + k * periode
                if -h * 0.05 < xe < w + h * 0.05:
                    _dessiner_cabine(painter, xe, self._y_cable(x), h * 0.030)

    def _dessiner_fumees(
        self, painter: QPainter, w: float, x0: float, periode: float, temps: float
    ) -> None:
        """Fumée des chalets, qui monte, s'élargit et se dissipe."""
        for i, (x, y, taille) in enumerate(self._cheminees):
            for k in range(2):
                xe = x0 + x + k * periode
                if not -taille * 2 < xe < w + taille * 2:
                    continue
                for j in range(7):
                    t = (j / 7 + temps * 0.075 + i * 0.37) % 1.0
                    r = taille * (0.045 + 0.17 * t)
                    painter.setBrush(
                        QColor(196, 207, 224, round(185 * (1 - t) * min(1.0, t * 8)))
                    )
                    painter.drawEllipse(
                        QPointF(
                            xe
                            + taille
                            * (0.42 * t * t + 0.04 * math.sin(temps + 9 * t + i)),
                            y - taille * 1.05 * t,
                        ),
                        r * 1.15,
                        r,
                    )

    def _dessiner_neige(
        self, painter: QPainter, w: float, h: float, distance: float, temps: float
    ) -> None:
        """Flocons : ils tombent avec le temps et défilent avec le train."""
        for flocon in self.flocons:
            balancement = math.sin(temps * 0.8 + flocon["phase"]) * h * 0.012
            x = (
                flocon["x"] * (w + 40) - distance * flocon["defilement"] + balancement
            ) % (w + 40) - 20
            y = (flocon["y"] + temps * flocon["vitesse"]) % 1.0 * (h + 20) - 10
            r = h * flocon["rayon"]
            painter.setBrush(QColor(255, 255, 255, flocon["alpha"]))
            painter.drawEllipse(QPointF(x, y), r, r)

    # --------------------------------------------------------------------------
    # Dessin principal
    # --------------------------------------------------------------------------

    def _composer(
        self, painter: QPainter, w: float, distance: float, temps: float
    ) -> None:
        """Superpose les plans, du plus lointain au plus proche."""
        h = self._cle[1]
        _poser_image(painter, self._ciel, 0.0, 0.0)

        for i, bande in enumerate(self._bandes):
            _poser_bande(painter, bande, w, distance, temps)
            x0 = _decalage(bande, distance, temps)
            if i == 2:
                self._dessiner_cabines(painter, w, h, x0, bande.periode, temps)
            elif i == 3:
                self._dessiner_fumees(painter, w, x0, bande.periode, temps)

        if self.neige_active:
            self._dessiner_neige(painter, w, h, distance, temps)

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

        Paramètres
        ----------
        painter :
            QPainter déjà actif.
        rect_scene :
            Rectangle complet de la scène.
        y_rail :
            Ordonnée de roulement des rails.
        distance :
            Distance visuelle parcourue, utilisée pour le défilement.
        temps : (dans `kwargs`)
            Temps en secondes, pour la neige, la fumée et les cabines. Par
            défaut, le temps écoulé depuis la création du paysage.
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
