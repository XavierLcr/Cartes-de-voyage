################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_7                                #
# Onglet 4.7.3 – Plume d'oie et lignes manuscrites de l'attente                #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math
import random
from functools import lru_cache

import numpy as np
from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QImage, QPainter, QPainterPath, QPen, QPolygonF

from _4_Interface._4_1_Onglets.onglet_4.onglet_4_4.onglet_4_4_10_outils import (
    degrade,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_7.onglet_4_7_1_style_parchemin import (
    ENCRE,
    LISSAGE,
)


# 1 -- Plume d'oie -------------------------------------------------------------


# La plume est dessinée debout, la pointe en (0, 0), sur 170 pixels de haut.
LONGUEUR_PLUME = 170.0
DEBUT_BARBES = 0.27
CADRE_PLUME = QRectF(-34, -178, 78, 184)


def _axe(t: float) -> QPointF:
    """Point de la hampe : 0 à la pointe d'écriture, 1 au bout de la plume."""

    return QPointF(24 * t**2.6, -LONGUEUR_PLUME * t)


def _largeur_barbes(u: float, cote: int) -> float:
    """Largeur des barbes : le bord d'attaque, à droite, est plus étroit."""

    profil = math.sin(math.pi * min(1.0, u) ** 0.62) ** 0.7 if 0 < u < 1 else 0.0

    return (10.5 if cote > 0 else 17.5) * profil


def _bout_barbe(u: float, cote: int, creux: float = 0.0) -> QPointF:
    """Extrémité d'une barbe, couchée vers le bout de la plume."""

    t = DEBUT_BARBES + (1 - DEBUT_BARBES) * u
    largeur = _largeur_barbes(u, cote) * (1 - creux)

    return _axe(min(1.0, t + 0.045 * (1 - u))) + QPointF(cote * largeur, -largeur * 0.5)


def _contour_barbes(cote: int) -> QPainterPath:
    """Un côté de la plume, entaillé là où les barbes se sont séparées."""

    entailles = {-1: ((0.30, 0.55), (0.62, 0.42)), 1: ((0.45, 0.5),)}[cote]
    chemin = QPainterPath(_axe(DEBUT_BARBES))

    for i in range(1, 61):
        u = i / 60
        creux = 0.0
        for position, force in entailles:
            ecart = u - position
            if 0 <= ecart < 0.05:
                creux = max(creux, force * (1 - ecart / 0.05))
        chemin.lineTo(_bout_barbe(u, cote, creux))

    for i in range(20, -1, -1):
        chemin.lineTo(_axe(DEBUT_BARBES + (1 - DEBUT_BARBES) * i / 20))
    chemin.closeSubpath()

    return chemin


def _dessiner_plume(painter: QPainter) -> None:
    """Plume blanche aux reflets lavande, hampe d'ivoire et pointe encrée."""

    cotes = {cote: _contour_barbes(cote) for cote in (-1, 1)}

    for cote, contour in cotes.items():
        painter.setPen(QPen(QColor(120, 104, 138, 120), 0.5))
        painter.setBrush(
            degrade(
                QPointF(-18, 0),
                QPointF(34, 0),
                (0.0, "#FFFFFF"),
                (0.42, "#EDE8F3"),
                (0.55, "#CDC2DB"),
                (1.0, "#F4F0F8"),
            )
        )
        painter.drawPath(contour)

        # Barbes, une ligne sur six étant plus marquée
        painter.save()
        painter.setClipPath(contour, Qt.ClipOperation.IntersectClip)
        for i in range(2, 100):
            u = i / 100
            t = DEBUT_BARBES + (1 - DEBUT_BARBES) * u
            force = 105 if i % 6 == 0 else 46
            painter.setPen(QPen(QColor(110, 94, 134, force), 0.55))
            depart = _axe(max(DEBUT_BARBES, t - 0.05))
            bout = _bout_barbe(u, cote)
            barbe = QPainterPath(depart)
            barbe.quadTo(
                depart
                + QPointF((bout - depart).x() * 0.55, (bout - depart).y() * 0.25),
                bout,
            )
            painter.drawPath(barbe)
        painter.restore()

    # Duvet à la naissance des barbes
    rng = random.Random(4)
    painter.setPen(QPen(QColor(246, 242, 250, 215), 0.7))
    for _ in range(26):
        t = rng.uniform(DEBUT_BARBES - 0.045, DEBUT_BARBES + 0.05)
        depart, sens = _axe(t), rng.choice((-1, 1))
        longueur = rng.uniform(4, 9)
        duvet = QPainterPath(depart)
        duvet.quadTo(
            depart + QPointF(sens * longueur * 0.7, -longueur * 0.1),
            depart + QPointF(sens * longueur, -longueur * rng.uniform(0.3, 1.1)),
        )
        painter.drawPath(duvet)

    # Hampe, qui s'affine vers le bout
    gauche, droite = [], []
    for i in range(31):
        t = 0.05 + 0.93 * i / 30
        demi = 1.9 * (1 - t) ** 0.7 + 0.25
        gauche.append(_axe(t) + QPointF(-demi, 0))
        droite.append(_axe(t) + QPointF(demi, 0))
    painter.setPen(QPen(QColor(120, 92, 60, 150), 0.4))
    painter.setBrush(
        degrade(
            QPointF(0, 0),
            QPointF(0, -LONGUEUR_PLUME),
            (0.0, "#C79C62"),
            (0.22, "#EAD6AC"),
            (0.5, "#FBF6EA"),
            (1.0, "#EFEAF4"),
        )
    )
    painter.drawPolygon(QPolygonF(gauche + droite[::-1]))

    # Bec taillé et encre
    bec = QPolygonF(
        [
            QPointF(0, 0),
            QPointF(-1.3, -5.5),
            QPointF(-2.1, -13),
            QPointF(2.1, -13),
            QPointF(0.9, -5.0),
        ]
    )
    painter.setPen(QPen(QColor("#2A1A12"), 0.4))
    painter.setBrush(
        degrade(
            QPointF(0, 0),
            QPointF(0, -13),
            (0.0, "#1C1220"),
            (0.55, "#3A2420"),
            (1.0, "#B98B54"),
        )
    )
    painter.drawPolygon(bec)


@lru_cache(maxsize=4)
def _images_plume(echelle: float) -> tuple[QImage, QImage]:
    """Plume et ombre de la plume, à la densité voulue."""

    images = []

    for ombre in (False, True):
        image = QImage(
            math.ceil(CADRE_PLUME.width() * echelle),
            math.ceil(CADRE_PLUME.height() * echelle),
            QImage.Format.Format_ARGB32_Premultiplied,
        )
        image.fill(Qt.GlobalColor.transparent)
        painter = QPainter(image)
        painter.setRenderHints(LISSAGE)
        painter.scale(echelle, echelle)
        painter.translate(-CADRE_PLUME.topLeft())

        if ombre:
            silhouette = _contour_barbes(-1).united(_contour_barbes(1))
            hampe = QPolygonF([_axe(0), _axe(0.12), _axe(0.3), _axe(0.31)])
            painter.setBrush(QColor(30, 14, 30, 26))
            for epaisseur in (7, 4.5, 2, 0.1):
                painter.setPen(QPen(QColor(30, 14, 30, 13), epaisseur))
                painter.drawPath(silhouette)
                painter.drawPolyline(hampe)
        else:
            _dessiner_plume(painter)

        painter.end()
        images.append(image)

    return images[0], images[1]


def dessiner_plume(
    painter: QPainter,
    pointe: QPointF,
    angle: float,
    hauteur: float,
    immersion: float,
    taille: float,
    ratio: float,
) -> None:
    """Dessine la plume, sa pointe d'écriture placée en `pointe`.

    angle : inclinaison en degrés, 0 pour une plume dressée vers le haut.
    hauteur : distance au papier, de 0 (la plume écrit) à 1 ; décale l'ombre.
    immersion : part de la pointe cachée dans l'encrier, de 0 à 1.
    """

    image, ombre = _images_plume(round(taille * ratio * 1.25, 2))

    painter.save()
    painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)

    painter.save()
    painter.translate(pointe + QPointF(9, 13) * hauteur * taille)
    painter.rotate(angle + 7)
    painter.scale(taille, taille)
    painter.setOpacity(1 - 0.45 * hauteur)
    painter.drawImage(CADRE_PLUME, ombre)
    painter.restore()

    painter.translate(pointe)
    painter.rotate(angle)
    painter.scale(taille, taille)
    if immersion > 0:
        painter.setClipRect(CADRE_PLUME.adjusted(0, 0, 0, -6 - 2 * immersion))
        painter.translate(0, 11 * immersion)
    painter.drawImage(CADRE_PLUME, image)
    painter.restore()


# 2 -- Écriture de l'attente ---------------------------------------------------


class LigneManuscrite:
    """Ligne d'écriture cursive illisible, que la plume trace peu à peu.

    Chaque lettre est une boucle de trochoïde : elle commence et finit sur la
    ligne, si bien que les lettres d'un mot s'enchaînent sans lever la plume.
    """

    HAUTEUR_X = 7.0
    PENTE = 0.32

    def __init__(
        self, largeur: float, rng: random.Random, vers_la_gauche: bool = False
    ):

        self.largeur = largeur
        self.mots = []
        x = 0.0

        while x < largeur - 26:
            mot = self._creer_mot(rng, largeur - x)
            if mot is None:
                break
            self.mots.append(mot + np.array([x, 0.0]))
            x = self.mots[-1][-1, 0] + rng.uniform(8, 13)

        if vers_la_gauche:
            self.mots = [
                mot * np.array([-1, 1]) + np.array([largeur, 0]) for mot in self.mots
            ]

        # Longueur d'encre cumulée, mot par mot
        self.longueurs = []
        total = 0.0
        for mot in self.mots:
            pas = np.hypot(*np.diff(mot, axis=0).T)
            self.longueurs.append(total + np.concatenate([[0.0], np.cumsum(pas)]))
            total = self.longueurs[-1][-1]
        self.longueur = total

    def _creer_mot(self, rng: random.Random, place: float) -> np.ndarray | None:
        """Suite de 2 à 9 lettres, ou None si la place manque."""

        n_lettres = min(rng.choice((2, 3, 4, 5, 5, 6, 7, 8, 9)), int((place - 6) / 8.2))
        if n_lettres < 2:
            return None

        t = np.linspace(0, 1, 13)[1:]
        morceaux, x = [np.zeros((1, 2))], 0.0

        for _ in range(n_lettres):
            tirage = rng.random()
            if tirage < 0.17:  # l, h, b…
                h, boucle, pas = 2.15, 2.6, 6.4
            elif tirage < 0.29:  # g, j, y…
                h, boucle, pas = -1.55, -2.7, 7.4
            elif tirage < 0.62:  # e, o, a…
                h, boucle, pas = 1.0, 2.9, 6.6
            else:  # n, u, i, m…
                h, boucle, pas = 0.92, -0.4, 6.0

            h *= self.HAUTEUR_X * rng.uniform(0.86, 1.12)
            pas *= rng.uniform(0.9, 1.2)
            y = h * (1 - np.cos(math.tau * t)) / 2
            morceaux.append(
                np.column_stack(
                    [x + pas * t - boucle * np.sin(math.tau * t) + self.PENTE * y, -y]
                )
            )
            x += pas

        return np.vstack(morceaux)

    def position(self, distance: float) -> QPointF:
        """Place de la plume après `distance` pixels d'encre."""

        for mot, longueurs in zip(self.mots, self.longueurs, strict=True):
            if distance <= longueurs[-1]:
                break

        return QPointF(
            float(np.interp(distance, longueurs, mot[:, 0])),
            float(np.interp(distance, longueurs, mot[:, 1])),
        )

    def dessiner(self, painter: QPainter, distance: float) -> None:
        """Trace l'encre déposée, la ligne de base étant à l'ordonnée 0."""

        encre = QColor(ENCRE)
        encre.setAlpha(215)
        painter.save()
        painter.setBrush(Qt.BrushStyle.NoBrush)

        for mot, longueurs in zip(self.mots, self.longueurs, strict=True):
            if distance <= longueurs[0]:
                break
            n = int(np.searchsorted(longueurs, distance, side="right"))
            points = QPolygonF([QPointF(x, y) for x, y in mot[:n].tolist()])
            if n < len(mot):
                points.append(self.position(distance))

            # Deux tracés décalés imitent les pleins et les déliés d'une plume.
            painter.setPen(QPen(encre, 0.85, cap=Qt.PenCapStyle.RoundCap))
            painter.drawPolyline(points)
            painter.drawPolyline(points.translated(0.7, -0.35))

        painter.restore()
