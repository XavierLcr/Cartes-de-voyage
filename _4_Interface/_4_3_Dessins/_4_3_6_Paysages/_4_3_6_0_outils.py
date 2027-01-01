################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_6_Paysages                                    #
# 4.3.6.0 – Ce que tous les paysages ont en commun                             #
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

from _0_Utilitaires._0_02_couleurs import (
    assombrir,
    degrade_haut_bas,
    eclaircir,
    melanger,
)


# 1 -- Couleurs ----------------------------------------------------------------


@lru_cache(maxsize=512)
def nuancier(rgba_1: int, rgba_2: int, n: int = 5) -> tuple[QBrush, ...]:
    """Pinceaux répartis entre deux couleurs, gardés d'une touche à l'autre."""

    c1, c2 = QColor.fromRgba(rgba_1), QColor.fromRgba(rgba_2)
    return tuple(QBrush(melanger(c1, c2, i / (n - 1))) for i in range(n))


# 2 -- Bandes défilantes -------------------------------------------------------


class Bande(NamedTuple):
    """Plan du décor, peint une seule fois et qui se répète sans raccord."""

    image: QImage
    y: float
    periode: float
    vitesse: float  # part de la distance du train
    derive: float  # déplacement propre, en pixels par seconde


def creer_bande(
    dessin: Callable[[QPainter, float], None],
    periode: float,
    y_haut: float,
    y_bas: float,
    ratio: float,
    vitesse: float,
    derive: float = 0.0,
) -> Bande:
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

    return Bande(image, haut / ratio, largeur / ratio, vitesse, derive)


def decalage_bande(bande: Bande, distance: float, temps: float) -> float:
    """Position de la bande, arrondie au pixel de l'écran."""

    ratio = bande.image.devicePixelRatio()
    decalage = (distance * bande.vitesse + temps * bande.derive) % bande.periode
    return -round(decalage * ratio) / ratio


def poser_image(painter: QPainter, image: QImage, x: float, y: float) -> None:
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


def poser_bande(
    painter: QPainter, bande: Bande, largeur: float, distance: float, temps: float
) -> None:
    """Affiche une bande autant de fois que nécessaire."""

    x = decalage_bande(bande, distance, temps)

    while x < largeur:
        poser_image(painter, bande.image, x, bande.y)
        x += bande.periode


def repetitions(x: float, marge: float, periode: float) -> list[float]:
    """Abscisses où peindre un élément pour qu'il traverse le raccord."""

    return [
        x + k * periode
        for k in (-1, 0, 1)
        if -marge < x + k * periode < periode + marge
    ]


# 3 -- Modèles posés plusieurs fois --------------------------------------------


def creer_vignettes(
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


def poser_vignette(
    painter: QPainter, vignette: QImage, x: float, y: float, periode: float
) -> None:
    """Pose un modèle, pied en (x, y), des deux côtés du raccord au besoin."""

    ratio = vignette.devicePixelRatio()
    largeur, hauteur = vignette.width() / ratio, vignette.height() / ratio

    for xr in repetitions(x, largeur / 2, periode):
        painter.drawImage(
            QPointF(
                round((xr - largeur / 2) * ratio) / ratio,
                round((y - hauteur * 0.90) * ratio) / ratio,
            ),
            vignette,
        )


# 4 -- Reliefs -----------------------------------------------------------------


def creer_profil(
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


def chemin_relief(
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


# 5 -- Nuages et arbres --------------------------------------------------------


def dessiner_nuage(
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
        degrade_haut_bas(y - largeur * 0.30, y, "#FFFFFF", "#F7FAFB", "#C9DAE6"),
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


def dessiner_feuillage(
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
        (0.35, 0.40, 0.68, 0.04, assombrir(couleur, 0.30)),
        (0.90, 0.19, 0.82, -0.05, couleur),
        (0.95, 0.12, 0.72, -0.18, melanger(couleur, "#D8DF7E", 0.24)),
        (0.85, 0.065, 0.66, -0.27, melanger(couleur, "#EEF0A0", 0.42)),
    )

    grain = math.sqrt(rx * ry)
    painter.setBrush(assombrir(couleur, 0.24))
    painter.drawEllipse(QPointF(x, y), rx * 0.80, ry * 0.76)

    for part, taille, etendue, decalage, teinte in passes:
        nuances = nuancier(teinte.rgba(), melanger(teinte, couleur, 0.35).rgba())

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


def dessiner_arbre(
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
    degrade.setColorAt(0.0, eclaircir(couleur_tronc, 0.18))
    degrade.setColorAt(1.0, assombrir(couleur_tronc, 0.35))
    painter.fillPath(tronc, QBrush(degrade))

    painter.setPen(
        QPen(
            assombrir(couleur_tronc, 0.15),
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
        dessiner_feuillage(
            painter,
            rng,
            x + dx * taille,
            y - dy * taille,
            taille * 0.32 * echelle,
            taille * 0.32 * echelle,
            couleur,
            round(details * echelle),
        )


# 6 -- Paysage -----------------------------------------------------------------


class Paysage:
    """
    Paysage qui défile derrière le train.

    Il est fait de plusieurs plans, du plus lointain au plus proche. Chacun est
    peint une seule fois, sur une bande qui se répète sans raccord : l'afficher
    ensuite ne coûte presque rien.

    Chaque paysage définit `_creer_ciel`, `_choisir_plans` et `_composer`.
    """

    def __init__(self, graine: int):
        self.graine = int(graine)
        self._horloge = time.monotonic()
        self.liberer()

    # 6.1 -- Préparation des plans ---------------------------------------------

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
            return lambda: creer_bande(
                lambda p, periode: dessin(p, rng, periode, h, y_rail),
                max(w * 1.10, w * 0.40 + h * etendue),
                y_haut,
                y_bas,
                ratio,
                vitesse,
                derive,
            )

        self._plans = self._choisir_plans(bande, h, y_rail)

    def _creer_ciel(self, w: float, h: float, y_rail: float, ratio: float) -> QImage:
        """Peint le ciel, qui ne défile pas."""

        raise NotImplementedError

    def _choisir_plans(self, bande: Callable, h: float, r: float) -> list[Callable]:
        """
        Liste les plans, du plus lointain au plus proche.

        `bande` prend la méthode qui peint le plan, son étendue en hauteurs de
        scène, son haut, son bas, sa vitesse par rapport au train et sa dérive
        propre, en pixels par seconde. `r` est l'ordonnée du rail.
        """

        raise NotImplementedError

    # 6.2 -- Dessin ------------------------------------------------------------

    def _regler(self, reglages: dict) -> None:
        """Applique les réglages propres à un paysage, reçus par `peindre`."""

    def _composer(
        self, painter: QPainter, w: float, distance: float, temps: float
    ) -> None:
        """Superpose les plans, du plus lointain au plus proche."""

        raise NotImplementedError

    def peindre(
        self,
        painter: QPainter,
        rect_scene: QRectF,
        y_rail: float,
        distance: float = 0.0,
        temps: float | None = None,
        **reglages,
    ) -> None:
        """
        Dessine le paysage complet, avant la gare, les rails et le train.

        distance : distance parcourue par le train, la même que pour les rails.
        temps    : instant des animations, en secondes ; par défaut, le temps
                   écoulé depuis la création du paysage.
        """

        if rect_scene.width() <= 0 or rect_scene.height() <= 0:
            return

        self._regler(reglages)
        if temps is None:
            temps = time.monotonic() - self._horloge

        ratio = painter.device().devicePixelRatioF()
        while not self.preparer(rect_scene, y_rail, ratio):
            pass

        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setClipRect(rect_scene, Qt.ClipOperation.IntersectClip)
        painter.translate(rect_scene.topLeft())
        self._composer(painter, rect_scene.width(), distance, temps)
        painter.restore()
