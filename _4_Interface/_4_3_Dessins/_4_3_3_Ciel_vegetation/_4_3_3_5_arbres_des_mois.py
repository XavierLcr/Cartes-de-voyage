################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_3_Ciel_vegetation                             #
# 4.3.3.5 – Un arbre pour chaque mois de l'année                               #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import math
import random
from collections.abc import Callable
from dataclasses import dataclass

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QLinearGradient, QPainter, QPainterPath

from _4_Interface._4_3_Dessins._4_3_2_Mer._4_3_2_00_outils import (
    courbe,
    crayon,
    melanger,
    ruban,
    translucide,
)

# Les arbres sont décrits dans un repère où le plus grand mesure 1, le pied en
# (0, 0) et la cime vers le haut, avec la lumière qui vient de la gauche.


# 1 -- Outils ------------------------------------------------------------------


@dataclass
class _Pinceau:
    """Ce dont chaque arbre a besoin pour se dessiner."""

    painter: QPainter
    part: float  # 0 pour l'arbre le moins fourni, 1 pour le plus fourni
    hasard: random.Random
    eclairer: Callable

    @property
    def hauteur(self) -> float:
        """Hauteur de l'arbre, qui dépend de ce qu'il est fourni."""

        return 0.46 + 0.54 * self.part

    def teintes(self, *couleurs: str) -> list:
        """Couleurs éclairées, de l'ombre à la lumière."""

        return [self.eclairer(couleur) for couleur in couleurs]


def _nuance(teintes: list, clarte: float) -> QColor:
    """Couleur d'une suite de teintes : 0 pour la première, 1 pour la dernière."""

    x = min(0.999, max(0.0, clarte)) * (len(teintes) - 1)
    return melanger(teintes[int(x)], teintes[int(x) + 1], x - int(x))


def _bois(p: _Pinceau, points: list, largeurs: list, teintes: list) -> None:
    """Dessine un tronc ou une branche, plus clair du côté de la lumière."""

    p.painter.setPen(Qt.PenStyle.NoPen)
    p.painter.fillPath(ruban(points, largeurs), teintes[0])
    p.painter.fillPath(
        ruban(
            [(x - 0.20 * e, y) for (x, y), e in zip(points, largeurs, strict=True)],
            [0.48 * e for e in largeurs],
        ),
        teintes[1],
    )


def _branche(
    p: _Pinceau,
    depart: tuple,
    arrivee: tuple,
    largeur: float,
    teintes: list,
    montee: float = 0.55,
) -> None:
    """Branche qui part vers le haut, puis s'étale vers son bouquet."""

    (x0, y0), (x1, y1) = depart, arrivee
    xc, yc = x0 + (x1 - x0) * 0.35, y0 + (y1 - y0) * montee
    points = [
        (
            (1 - t) ** 2 * x0 + 2 * t * (1 - t) * xc + t * t * x1,
            (1 - t) ** 2 * y0 + 2 * t * (1 - t) * yc + t * t * y1,
        )
        for t in (0.0, 0.33, 0.66, 1.0)
    ]
    _bois(p, points, [largeur * f for f in (1.0, 0.72, 0.48, 0.20)], teintes)


def _feuilles(
    p: _Pinceau,
    masses: list,
    teintes: list,
    n: int,
    taille: float = 0.026,
    allongement: float = 1.5,
    angle: float | None = None,
    fond: float = 1.0,
) -> None:
    """
    Dessine le feuillage, bouquet par bouquet, du fond vers l'avant.

    masses : bouquets (x, y, demi-largeur, demi-hauteur) ;
    teintes : couleurs de l'ombre à la lumière ;
    n : nombre de feuilles d'un bouquet moyen de l'arbre le plus fourni ;
    angle : inclinaison des feuilles en degrés, au hasard par défaut ;
    fond : épaisseur du feuillage à l'ombre, derrière les autres feuilles.
    """

    painter, hasard = p.painter, p.hasard
    painter.setPen(Qt.PenStyle.NoPen)

    gauche = min(x - rx for x, _, rx, _ in masses)
    droite = max(x + rx for x, _, rx, _ in masses)
    haut = min(y - ry for _, y, _, ry in masses)
    bas = max(y + ry for _, y, _, ry in masses)
    aire = sum(rx * ry for _, _, rx, ry in masses) / len(masses)
    n *= 0.30 + 0.70 * p.part

    # Quelques dizaines de couleurs suffisent pour des centaines de feuilles
    rampe = [_nuance(teintes, i / 40) for i in range(41)]

    def couleur(clarte: float) -> QColor:
        return rampe[round(40 * min(1.0, max(0.0, clarte)))]

    for x, y, rx, ry in masses:
        # De larges feuilles sombres bouchent les trous d'un arbre fourni
        for _ in range(round(54 * fond * p.part * rx * ry / aire)):
            tour, rayon = hasard.uniform(0, math.tau), math.sqrt(hasard.random())
            painter.setBrush(couleur(hasard.uniform(0.02, 0.24)))
            painter.drawEllipse(
                QPointF(
                    x + 0.88 * rx * rayon * math.cos(tour),
                    y + 0.88 * ry * rayon * math.sin(tour),
                ),
                taille * hasard.uniform(0.80, 1.15),
                taille * hasard.uniform(0.70, 0.95),
            )

        feuilles = []
        for _ in range(max(3, round(n * rx * ry / aire))):
            tour, rayon = hasard.uniform(0, math.tau), math.sqrt(hasard.random())
            dx, dy = rayon * math.cos(tour), rayon * math.sin(tour)
            xf, yf = x + dx * rx, y + dy * ry
            clarte = 0.50 - 0.30 * dx - 0.42 * dy + hasard.gauss(0, 0.09)
            clarte -= 0.24 * ((xf - gauche) / (droite - gauche) - 0.5)
            clarte -= 0.24 * ((yf - haut) / (bas - haut) - 0.5)
            feuilles.append((clarte, xf, yf, hasard.uniform(0.75, 1.25)))

        for clarte, xf, yf, grandeur in sorted(feuilles):
            painter.save()
            painter.translate(xf, yf)
            painter.rotate(
                hasard.uniform(0, 180) if angle is None else hasard.gauss(angle, 14)
            )
            painter.setBrush(couleur(clarte))
            cote = taille * grandeur
            painter.drawEllipse(QPointF(0, 0), cote * 0.62, cote * 0.62 / allongement)
            painter.restore()


def _bouquets(p: _Pinceau, formes: list, largeur: float, bas: float) -> list:
    """
    Place des bouquets dans la couronne de l'arbre.

    formes : bouquets (u, v, r), avec u de -1 à gauche à 1 à droite, v de 0 en
    bas à 1 à la cime, et r la taille ; largeur : celle de la couronne ; bas :
    départ de la couronne, en part de la hauteur de l'arbre.
    """

    h = p.hauteur
    largeur *= h * (0.80 + 0.20 * p.part)
    epaisseur = h * (1 - bas)
    ampleur = 0.74 + 0.26 * p.part
    return [
        (
            u * largeur / 2 * (1 - r * 0.62),
            -h * bas - epaisseur * (r * 0.42 + v * (1 - r * 0.84)),
            r * largeur / 2 * ampleur,
            r * epaisseur * 0.46 * ampleur,
        )
        for u, v, r in formes
    ]


def _feuilles_tombees(p: _Pinceau, teintes: list, n: int, etendue: float) -> None:
    """Dessine un tapis de feuilles ou de pétales au pied de l'arbre."""

    p.painter.setPen(Qt.PenStyle.NoPen)
    for _ in range(round(n * (0.35 + 0.65 * p.part))):
        p.painter.setBrush(_nuance(teintes, p.hasard.uniform(0.25, 1.0)))
        p.painter.drawEllipse(
            QPointF(p.hasard.gauss(0, etendue / 2), p.hasard.uniform(-0.008, 0.030)),
            0.013,
            0.007,
        )


# 2 -- Arbres à feuilles -------------------------------------------------------


# Couronnes, du bouquet le plus lointain au plus proche
_RONDE = [
    (0.00, 0.92, 0.62),
    (-0.62, 0.66, 0.56),
    (0.62, 0.70, 0.56),
    (0.10, 0.62, 0.66),
    (-0.90, 0.30, 0.50),
    (0.92, 0.32, 0.50),
    (-0.30, 0.26, 0.58),
    (0.42, 0.18, 0.54),
]
_ETALEE = [
    (0.05, 0.98, 0.56),
    (-0.60, 0.78, 0.52),
    (0.62, 0.84, 0.50),
    (-1.00, 0.36, 0.46),
    (1.00, 0.42, 0.46),
    (0.02, 0.50, 0.58),
    (-0.52, 0.16, 0.44),
    (0.56, 0.12, 0.44),
]
_OVALE = [
    (0.00, 1.00, 0.52),
    (-0.42, 0.78, 0.52),
    (0.46, 0.80, 0.50),
    (-0.86, 0.46, 0.52),
    (0.88, 0.48, 0.52),
    (0.04, 0.56, 0.64),
    (-0.52, 0.14, 0.52),
    (0.54, 0.12, 0.52),
    (0.00, 0.10, 0.46),
]


def _arbre_a_feuilles(
    p: _Pinceau,
    formes: list,
    largeur: float,
    bas: float,
    bois: list,
    teintes: list,
    n: int,
    tronc: float = 0.052,
    courbure: float = 0.0,
    fourche: float = 0.90,
    **reglages,
) -> list:
    """
    Dessine un tronc, ses branches et son feuillage ; renvoie ses bouquets.

    tronc : largeur au pied ; courbure : écart du tronc à mi-hauteur ;
    fourche : hauteur du départ des branches, en part de celle de la couronne.
    """

    h, masses = p.hauteur, _bouquets(p, formes, largeur, bas)
    e = tronc * (0.50 + 0.50 * p.part)
    y = -h * bas * fourche

    for x, y_bouquet, *_ in masses:
        _branche(p, (0, y), (x, y_bouquet), e * 0.62, bois)
    _bois(
        p,
        [(0, 0.012), (courbure * 0.5, y * 0.12), (courbure, y * 0.55), (0, y * 1.08)],
        [e * 1.75, e * 1.10, e * 0.92, e * 0.80],
        bois,
    )
    _feuilles(p, masses, teintes, n, **reglages)
    return masses


def _dessiner_amandier(p: _Pinceau) -> None:
    """Mars : un amandier en fleurs, blanc à peine rosé, sans une feuille."""

    fleurs = p.teintes("#C9A3B4", "#EBCBD6", "#FBEDF1", "#FFFFFF")
    masses = _arbre_a_feuilles(
        p,
        _ETALEE,
        largeur=0.50,
        bas=0.34,
        bois=p.teintes("#4A3730", "#7A6052"),
        teintes=fleurs,
        n=62,
        tronc=0.050,
        courbure=-0.022,
        fourche=0.82,
        allongement=1.12,
        taille=0.024,
        fond=0.30,
    )
    # Cœur rose des fleurs
    p.painter.setBrush(translucide(p.eclairer("#D8618C"), 210))
    for x, y, rx, ry in masses:
        for _ in range(round(2 + 6 * p.part)):
            p.painter.drawEllipse(
                QPointF(
                    x + rx * p.hasard.uniform(-0.8, 0.8),
                    y + ry * p.hasard.uniform(-0.8, 0.8),
                ),
                0.0052,
                0.0052,
            )
    _feuilles_tombees(p, fleurs, 16, 0.22)


def _dessiner_cerisier(p: _Pinceau) -> None:
    """Avril : un cerisier rose, et ses pétales à ses pieds."""

    fleurs = p.teintes("#C2507F", "#EA86AC", "#F9B4CC", "#FFE3EC")
    _arbre_a_feuilles(
        p,
        _RONDE,
        largeur=0.50,
        bas=0.28,
        bois=p.teintes("#4B2F2C", "#80574C"),
        teintes=fleurs,
        n=84,
        tronc=0.056,
        courbure=0.020,
        allongement=1.15,
        taille=0.025,
    )
    _feuilles_tombees(p, fleurs, 26, 0.27)


def _dessiner_marronnier(p: _Pinceau) -> None:
    """Mai : un marronnier dru, dressé de chandelles blanches."""

    painter = p.painter
    masses = _arbre_a_feuilles(
        p,
        _OVALE,
        largeur=0.49,
        bas=0.22,
        bois=p.teintes("#4F3B2B", "#836650"),
        teintes=p.teintes("#1F5B2A", "#3B8A37", "#62B246", "#A5DB66"),
        n=66,
        tronc=0.062,
        allongement=2.0,
        taille=0.034,
    )
    blanc, rose = p.eclairer("#FFFDF4"), p.eclairer("#F0A9B4")
    ombre = p.eclairer("#D8DCC0")
    painter.setPen(Qt.PenStyle.NoPen)
    for x, y, rx, ry in masses:
        for ecart in (-0.55, 0.05, 0.60)[: 1 + round(2 * p.part)]:
            xc = x + rx * (ecart + p.hasard.uniform(-0.12, 0.12))
            yc = y - ry * (0.62 - 0.45 * abs(ecart) + p.hasard.uniform(-0.2, 0.1))
            for i in range(5):
                demi = 0.0115 * (1 - i * 0.17)
                for couleur, dx in ((ombre, 0.003), (blanc, -0.001)):
                    painter.setBrush(couleur)
                    painter.drawEllipse(QPointF(xc + dx, yc - i * 0.0105), demi, 0.0072)
            painter.setBrush(rose)
            painter.drawEllipse(QPointF(xc, yc - 0.006), 0.0035, 0.0035)


def _dessiner_tilleul(p: _Pinceau) -> None:
    """Juin : un tilleul vert tendre, tout en fleurs dorées."""

    masses = _arbre_a_feuilles(
        p,
        _OVALE,
        largeur=0.46,
        bas=0.20,
        bois=p.teintes("#584634", "#8D755B"),
        teintes=p.teintes("#3C7A2C", "#66A93A", "#96CE4F", "#D3EE86"),
        n=74,
        tronc=0.056,
        allongement=1.25,
        taille=0.027,
    )
    p.painter.setBrush(p.eclairer("#FFF3A6"))
    for x, y, rx, ry in masses:
        for _ in range(round(3 + 8 * p.part)):
            tour = p.hasard.uniform(0, math.tau)
            p.painter.drawEllipse(
                QPointF(
                    x + rx * 0.82 * math.cos(tour) * p.hasard.random() ** 0.5,
                    y + ry * 0.82 * math.sin(tour) * p.hasard.random() ** 0.5,
                ),
                0.0062,
                0.0062,
            )


def _dessiner_pin_parasol(p: _Pinceau) -> None:
    """Juillet : un pin parasol, haut sur tronc, le feuillage à plat."""

    h, painter = p.hauteur, p.painter
    bois = p.teintes("#7A4632", "#C07F5C")
    demi = 0.265 * h * (0.82 + 0.18 * p.part)
    masses = [
        (u * demi, -h * v, demi * rx, h * ry)
        for u, v, rx, ry in (
            (0.02, 0.915, 0.62, 0.080),
            (-0.46, 0.860, 0.50, 0.074),
            (0.48, 0.866, 0.50, 0.072),
            (-0.74, 0.790, 0.36, 0.056),
            (0.76, 0.796, 0.34, 0.056),
            (0.00, 0.800, 0.52, 0.066),
        )
    ]
    e = 0.046 * (0.55 + 0.45 * p.part)
    fut = [(0, 0.012), (0.012, -h * 0.20), (0.024, -h * 0.42), (0.006, -h * 0.60)]
    for x, y, *_ in masses:
        _branche(p, fut[-1], (x, y), e * 0.62, bois, montee=0.40)
    _bois(p, fut, [e * 1.5, e, e * 0.86, e * 0.78], bois)

    # Écorce en plaques
    painter.setPen(crayon(translucide(p.eclairer("#4E2A1E"), 130), 0.0045))
    for i in range(9):
        y = -h * (0.05 + 0.058 * i)
        x = 0.022 * math.sin(math.pi * min(1.0, -y / (h * 0.70)))
        cote = e * 0.30 * (1 if i % 2 else -1)
        painter.drawLine(QPointF(x + cote, y), QPointF(x + cote * 0.2, y - 0.014))

    _feuilles(
        p,
        masses,
        p.teintes("#1C4B30", "#32743C", "#569A48", "#94C865"),
        n=78,
        taille=0.028,
        allongement=3.2,
        angle=90,
    )


def _dessiner_pommier(p: _Pinceau) -> None:
    """Septembre : un pommier chargé de pommes rouges."""

    painter = p.painter
    masses = _arbre_a_feuilles(
        p,
        _RONDE,
        largeur=0.51,
        bas=0.24,
        bois=p.teintes("#54402F", "#8C6F55"),
        teintes=p.teintes("#3B6427", "#6C9635", "#A2BC4A", "#DADF80"),
        n=84,
        tronc=0.056,
        courbure=0.018,
        allongement=1.7,
        taille=0.030,
    )

    rouge, ombre = p.eclairer("#E0342F"), p.eclairer("#97191F")
    reflet = translucide(p.eclairer("#FFFFFF"), 200)
    places = [
        (x + rx * u, y + ry * v)
        for x, y, rx, ry in masses
        for u, v in ((-0.42, 0.30), (0.44, -0.10), (0.05, 0.72))
    ]
    p.hasard.shuffle(places)
    places = places[: round(4 + 15 * p.part)]
    places += [(-0.12, 0.012), (0.15, 0.020)][: round(2 * p.part)]
    painter.setPen(Qt.PenStyle.NoPen)
    for x, y in places:
        painter.setBrush(ombre)
        painter.drawEllipse(QPointF(x + 0.002, y + 0.002), 0.0165, 0.0160)
        painter.setBrush(rouge)
        painter.drawEllipse(QPointF(x - 0.001, y - 0.001), 0.0145, 0.0140)
        painter.setBrush(reflet)
        painter.drawEllipse(QPointF(x - 0.0055, y - 0.0055), 0.0042, 0.0036)


def _dessiner_erable(p: _Pinceau) -> None:
    """Octobre : un érable qui flamboie."""

    feuilles = p.teintes("#8E1F1C", "#CF3A22", "#F0702B", "#FFC04D")
    _feuilles_tombees(p, feuilles, 26, 0.28)
    _arbre_a_feuilles(
        p,
        _OVALE,
        largeur=0.48,
        bas=0.24,
        bois=p.teintes("#46332B", "#7B5F4E"),
        teintes=feuilles,
        n=72,
        tronc=0.054,
        courbure=-0.014,
        allongement=1.35,
        taille=0.030,
    )


def _dessiner_chene(p: _Pinceau) -> None:
    """Novembre : un chêne roux, noueux, qui perd ses feuilles."""

    feuilles = p.teintes("#5E3418", "#9A5A22", "#CB8A34", "#EDBE66")
    _feuilles_tombees(p, feuilles, 44, 0.31)
    _arbre_a_feuilles(
        p,
        _ETALEE,
        largeur=0.53,
        bas=0.28,
        bois=p.teintes("#3E2E26", "#705645"),
        teintes=feuilles,
        n=56,
        tronc=0.072,
        courbure=0.026,
        fourche=0.86,
        allongement=1.8,
        taille=0.030,
        fond=0.22,
    )


# 3 -- Conifères et arbres d'hiver ---------------------------------------------


def _etages(
    p: _Pinceau, largeur: float, n: int, teintes: list, neige: list | None = None
) -> list:
    """
    Dessine les étages de branches d'un sapin, du bas vers la cime.

    neige : couleurs de la neige posée, de l'ombre à la lumière. Renvoie, pour
    chaque étage, sa demi-largeur, la hauteur de ses pointes et son épaisseur.
    """

    painter, h, hasard = p.painter, p.hauteur, p.hasard
    largeur *= h * (0.76 + 0.24 * p.part)
    epaisseur = h * 0.94 / n * 1.85
    etages = []

    for i in range(n):
        k = i / (n - 1)
        demi = largeur / 2 * (0.19 + 0.81 * (1 - k) ** 0.92)
        y = -h * (0.095 + (0.905 - 1.85 * 0.94 / n * 0.93) * k)
        sommet = QPointF(0, max(-h, y - epaisseur))
        etages.append((demi, y, y - sommet.y()))

        # Contour : deux pentes creusées, et un bas en dents irrégulières
        etage = QPainterPath(sommet)
        etage.quadTo(-demi * 0.30, y - epaisseur * 0.30, -demi, y)
        dents = max(4, round(3 + demi / 0.030))
        for j in range(dents):
            x0 = -demi + 2 * demi * j / dents
            x1 = -demi + 2 * demi * (j + 1) / dents
            fond = y + epaisseur * 0.15 * math.sin(math.pi * (j + 0.5) / dents)
            pointe = fond + epaisseur * hasard.uniform(0.07, 0.15)
            etage.lineTo(x0 + (x1 - x0) * 0.45, pointe)
            etage.lineTo(x1, y if j == dents - 1 else fond - epaisseur * 0.05)
        etage.quadTo(demi * 0.30, y - epaisseur * 0.30, sommet.x(), sommet.y())
        etage.closeSubpath()

        cote = QLinearGradient(-demi, 0, demi, 0)
        for position, clarte in ((0.0, 0.95), (0.42, 0.55), (1.0, 0.05)):
            cote.setColorAt(position, _nuance(teintes, clarte))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.fillPath(etage, cote)

        # Ombre portée par l'étage du dessus
        ombre = QLinearGradient(0, y - epaisseur * 0.62, 0, y - epaisseur * 0.05)
        ombre.setColorAt(0.0, translucide(teintes[0], 175))
        ombre.setColorAt(1.0, translucide(teintes[0], 0))
        painter.fillPath(etage, ombre)

        # Aiguilles
        painter.setPen(crayon(translucide(teintes[-1], 120), 0.0042))
        for _ in range(round(4 + 26 * demi / 0.2 * 0.5)):
            u = hasard.uniform(-0.85, 0.55)
            yb = y + epaisseur * hasard.uniform(-0.22, 0.10)
            painter.drawLine(
                QPointF(u * demi, yb), QPointF(u * demi * 1.07, yb + epaisseur * 0.09)
            )

        if neige:
            painter.setPen(Qt.PenStyle.NoPen)
            for sens, couleur in ((1, neige[0]), (-1, neige[-1])):
                pente = [
                    (sens * demi * u, y - epaisseur * v)
                    for u, v in ((0.16, 0.56), (0.42, 0.27), (0.72, 0.13), (1.0, 0.005))
                ]
                painter.fillPath(
                    ruban(pente, [epaisseur * e for e in (0.05, 0.19, 0.17, 0.05)]),
                    couleur,
                )
            # Paquets de neige au bout des branches, bombés et festonnés
            u = -0.80 + 0.22 * (i % 2)
            while u < 0.70:
                large = hasard.uniform(0.26, 0.46)
                a, b = u * demi, (u + large) * demi
                milieu = u + large / 2
                bas = y + epaisseur * (0.10 - 0.10 * milieu * milieu)
                haut = epaisseur * hasard.uniform(0.14, 0.24)
                paquet = QPainterPath(QPointF(a, bas))
                paquet.cubicTo(a, bas - haut, b, bas - haut, b, bas)
                for j in range(3):
                    x0, x1 = b + (a - b) * j / 3, b + (a - b) * (j + 1) / 3
                    creux = bas + epaisseur * hasard.uniform(0.03, 0.10)
                    paquet.quadTo((x0 + x1) / 2, creux, x1, bas)
                painter.fillPath(paquet, _nuance(neige, 0.85 - 0.75 * max(0, milieu)))
                u += large + hasard.uniform(0.16, 0.40)

    return etages


def _dessiner_epicea(p: _Pinceau) -> None:
    """Janvier : un épicéa chargé de neige."""

    neige = p.teintes("#B4CCEA", "#E4EFFB", "#FFFFFF")
    e = 0.050 * (0.6 + 0.4 * p.part)
    _bois(
        p,
        [(0, 0.012), (0, -0.07), (0, -0.20 * p.hauteur)],
        [e * 1.3, e, e * 0.8],
        p.teintes("#3E2C26", "#6B5043"),
    )
    _etages(
        p,
        largeur=0.45,
        n=round(4 + 3 * p.part),
        teintes=p.teintes("#12392F", "#1F5743", "#3A7F5D"),
        neige=neige,
    )
    p.painter.setPen(Qt.PenStyle.NoPen)
    p.painter.setBrush(neige[-1])
    p.painter.drawEllipse(QPointF(0, -p.hauteur * 0.985), 0.011, 0.018)
    # Congère au pied
    p.painter.drawPath(
        courbe([(-0.13, 0.02), (-0.05, -0.022), (0.05, -0.012), (0.13, 0.02)])
    )


def _dessiner_sapin_de_noel(p: _Pinceau) -> None:
    """Décembre : le sapin de Noël, avec ses guirlandes et son étoile."""

    painter = p.painter
    e = 0.052 * (0.6 + 0.4 * p.part)
    _bois(
        p,
        [(0, 0.012), (0, -0.07), (0, -0.20 * p.hauteur)],
        [e * 1.3, e, e * 0.8],
        p.teintes("#4A3226", "#7C5A44"),
    )
    etages = _etages(
        p,
        largeur=0.47,
        n=round(4 + 2 * p.part),
        teintes=p.teintes("#0F4A2C", "#1D7040", "#48A05A"),
    )

    # Les lampes éclairent d'elles-mêmes : la nuit ne les assombrit pas
    couleurs = ("#E5383B", "#FFC53D", "#4DA8F0", "#F47BB0")
    dore = QColor("#FFE08A")
    painter.setPen(Qt.PenStyle.NoPen)
    for i, (demi, y, epaisseur) in enumerate(etages):
        n = max(3, round(demi / 0.030))
        for j in range(n + 1):
            u = -0.82 + 1.64 * j / n
            pli = y - epaisseur * (0.26 - 0.20 * (1 - u * u))
            painter.setBrush(translucide(dore, 70))
            painter.drawEllipse(QPointF(u * demi, pli), 0.0125, 0.0125)
            painter.setBrush(dore)
            painter.drawEllipse(QPointF(u * demi, pli), 0.0058, 0.0058)
        for j, u in enumerate((-0.70, -0.18, 0.32, 0.80)):
            if demi < 0.05 and j % 2:
                continue
            centre = QPointF(u * demi, y + epaisseur * 0.10 * (1 - u * u))
            couleur = QColor(couleurs[(i * 3 + j) % len(couleurs)])
            painter.setBrush(melanger(couleur, "#301020", 0.28))
            painter.drawEllipse(centre, 0.0165, 0.0165)
            painter.setBrush(couleur)
            painter.drawEllipse(centre - QPointF(0.002, 0.002), 0.0138, 0.0138)
            painter.setBrush(QColor(255, 255, 255, 205))
            painter.drawEllipse(centre - QPointF(0.006, 0.006), 0.0042, 0.0042)

    # Étoile
    centre = QPointF(0, -p.hauteur)
    painter.setBrush(translucide(dore, 60))
    painter.drawEllipse(centre, 0.052, 0.052)
    etoile = QPainterPath()
    for i in range(10):
        rayon = 0.036 if i % 2 == 0 else 0.0155
        tour = math.radians(-90 + 36 * i)
        point = centre + QPointF(rayon * math.cos(tour), rayon * math.sin(tour))
        etoile.lineTo(point) if i else etoile.moveTo(point)
    etoile.closeSubpath()
    painter.setBrush(QColor("#FFCE3A"))
    painter.drawPath(etoile)


def _dessiner_bouleau(p: _Pinceau) -> None:
    """Février : un bouleau couvert de givre."""

    painter, h, hasard = p.painter, p.hauteur, p.hasard
    ecorce = p.teintes("#A9B6C8", "#F6F8FC")
    givre = p.teintes("#9DB9DC", "#CFE1F5", "#FFFFFF")
    e = 0.042 * (0.55 + 0.45 * p.part)
    fut = [(0, 0.012), (0.010, -h * 0.30), (-0.008, -h * 0.62), (0.004, -h * 0.97)]

    # Rameaux qui s'élèvent puis retombent, garnis de givre
    n = round(7 + 13 * p.part)
    largeur = 0.225 * h * (0.80 + 0.20 * p.part)
    rameaux = []
    for i in range(n):
        k = i / (n - 1)
        sens = 1 if i % 2 else -1
        depart = -h * (0.34 + 0.60 * k)
        portee = sens * largeur * (0.42 + 0.58 * math.sin(math.pi * (0.22 + 0.72 * k)))
        portee *= hasard.uniform(0.82, 1.08)
        haut = depart - h * 0.085
        chute = h * hasard.uniform(0.15, 0.24) * (1 - 0.35 * k)
        rameaux.append(
            [
                (0, depart),
                (portee * 0.45, haut),
                (portee * 0.84, haut + chute * 0.34),
                (portee, haut + chute),
            ]
        )

    painter.setBrush(Qt.BrushStyle.NoBrush)
    for points in rameaux:
        painter.setPen(crayon(p.eclairer("#7C6A72"), 0.0085))
        painter.drawPath(courbe(points))
    for points in rameaux:
        chemin = courbe(points)
        painter.setPen(crayon(translucide(givre[1], 190), 0.0062))
        painter.drawPath(chemin.translated(-0.002, -0.004))
        painter.setPen(Qt.PenStyle.NoPen)
        for _ in range(round(16 + 22 * p.part)):
            position = chemin.pointAtPercent(hasard.uniform(0.22, 1.0))
            ecart = QPointF(hasard.gauss(0, 0.012), abs(hasard.gauss(0, 0.026)))
            painter.setBrush(_nuance(givre, hasard.uniform(0.15, 1.0)))
            cote = hasard.uniform(0.0055, 0.0115)
            painter.drawEllipse(position + ecart, cote, cote)
        painter.setBrush(Qt.BrushStyle.NoBrush)

    # Écorce blanche, tachée de noir
    _bois(p, fut, [e * 1.45, e, e * 0.70, e * 0.16], ecorce)
    painter.setPen(crayon(p.eclairer("#3A3A46"), 0.0068))
    for i in range(round(7 + 5 * p.part)):
        y = -h * (0.05 + 0.055 * i)
        demi = e * 0.40 * (1 + y / h * 0.5)
        x = 0.006 * math.sin(-y / h * 5)
        if i % 2:
            painter.drawLine(QPointF(x - demi, y), QPointF(x - demi * 0.1, y + 0.003))
        else:
            painter.drawLine(QPointF(x + demi * 0.2, y), QPointF(x + demi, y - 0.003))


def _dessiner_cypres(p: _Pinceau) -> None:
    """Août : un cyprès de Provence, droit et serré."""

    h = p.hauteur
    demi = 0.098 * (0.62 + 0.38 * p.part) * (0.60 + 0.40 * h)
    e = 0.034
    _bois(
        p,
        [(0, 0.012), (0, -0.05), (0, -0.16 * h)],
        [e * 1.3, e, e],
        p.teintes("#4C3A2C", "#7E654E"),
    )
    masses = []
    for i in range(9):
        k = 1 - i / 8
        renflement = math.sin(math.pi * (0.20 + 0.72 * k) ** 0.80) ** 0.85
        masses.append(
            (
                demi * 0.16 * (-1) ** i,
                -h * (0.13 + 0.76 * k),
                demi * max(0.24, renflement),
                h * 0.105,
            )
        )
    _feuilles(
        p,
        masses,
        p.teintes("#123A28", "#235A38", "#3F7F48", "#7FB062"),
        n=64,
        taille=0.036,
        allongement=3.0,
        angle=-84,
    )


# 4 -- Jeune plant -------------------------------------------------------------


# Couleurs du feuillage de chaque mois, pour les jeunes plants
_TEINTES_PLANTS = {
    2: ("#9DB9DC", "#CFE1F5", "#FFFFFF"),
    3: ("#EBCBD6", "#FBEDF1", "#FFFFFF"),
    4: ("#EA86AC", "#F9B4CC", "#FFE3EC"),
    5: ("#3B8A37", "#62B246", "#A5DB66"),
    6: ("#66A93A", "#96CE4F", "#D3EE86"),
    7: ("#32743C", "#569A48", "#94C865"),
    9: ("#6C9635", "#A2BC4A", "#DADF80"),
    10: ("#CF3A22", "#F0702B", "#FFC04D"),
    11: ("#9A5A22", "#CB8A34", "#EDBE66"),
}


def _dessiner_jeune_plant(p: _Pinceau, mois: int) -> None:
    """Un mois sans voyage : un plant de l'année, attaché à son tuteur."""

    painter = p.painter

    # Tuteur et butte de terre
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(p.eclairer("#8A6A4C" if mois > 2 and mois < 12 else "#F2F7FD"))
    painter.drawEllipse(QPointF(0, 0.010), 0.060, 0.017)
    painter.setPen(crayon(p.eclairer("#B98F5F"), 0.013))
    painter.drawLine(QPointF(0.032, 0.006), QPointF(0.032, -0.175))

    if mois not in _TEINTES_PLANTS:
        # Conifères : trois petits étages, ou une petite flamme
        teintes = p.teintes("#17493A", "#2B6B4C", "#4E9267")
        painter.setPen(Qt.PenStyle.NoPen)
        for i in range(3):
            y, demi = -0.030 - 0.052 * i, 0.058 - 0.014 * i
            demi *= 0.55 if mois == 8 else 1.0
            etage = QPainterPath(QPointF(0, y - 0.095))
            etage.quadTo(-demi * 0.35, y - 0.030, -demi, y)
            etage.quadTo(0, y + 0.022, demi, y)
            etage.quadTo(demi * 0.35, y - 0.030, 0, y - 0.095)
            cote = QLinearGradient(-demi, 0, demi, 0)
            cote.setColorAt(0.0, teintes[2])
            cote.setColorAt(1.0, teintes[0])
            painter.fillPath(etage, cote)
            if mois == 1:
                painter.setBrush(p.eclairer("#FFFFFF"))
                painter.drawEllipse(QPointF(-demi * 0.55, y - 0.006), 0.018, 0.008)
                painter.drawEllipse(QPointF(demi * 0.45, y - 0.004), 0.015, 0.007)
        return

    tige = courbe([(0, 0.006), (-0.004, -0.09), (0.002, -0.185)])
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(crayon(p.eclairer("#6B5140"), 0.012))
    painter.drawPath(tige)
    painter.setPen(crayon(p.eclairer("#D9C9A8"), 0.008))
    painter.drawLine(QPointF(-0.004, -0.112), QPointF(0.034, -0.118))

    teintes = p.teintes(*_TEINTES_PLANTS[mois])
    painter.setPen(Qt.PenStyle.NoPen)
    for y, cote, tour in (
        (-0.095, -1, 28),
        (-0.128, 1, -30),
        (-0.150, -1, 35),
        (-0.170, 1, -42),
        (-0.190, -1, 58),
        (-0.196, 1, -72),
    ):
        painter.save()
        painter.translate(0, y)
        painter.rotate(tour if cote < 0 else tour)
        painter.setBrush(teintes[2 if cote < 0 else 1])
        painter.drawEllipse(QPointF(cote * 0.026, 0), 0.025, 0.0125)
        painter.restore()


# 5 -- Dessin d'un arbre -------------------------------------------------------


_ARBRES = {
    1: _dessiner_epicea,
    2: _dessiner_bouleau,
    3: _dessiner_amandier,
    4: _dessiner_cerisier,
    5: _dessiner_marronnier,
    6: _dessiner_tilleul,
    7: _dessiner_pin_parasol,
    8: _dessiner_cypres,
    9: _dessiner_pommier,
    10: _dessiner_erable,
    11: _dessiner_chene,
    12: _dessiner_sapin_de_noel,
}


def hauteur_arbre(part: float) -> float:
    """Hauteur d'un arbre, 1 étant celle du plus grand ; un plant mesure 0,21."""

    return 0.46 + 0.54 * min(1.0, part) if part > 0 else 0.21


def dessiner_arbre_du_mois(
    painter: QPainter,
    pied: QPointF,
    taille: float,
    mois: int,
    part: float,
    eclairer: Callable = QColor,
) -> None:
    """
    Dessine l'arbre d'un mois, toujours le même d'une fois à l'autre.

    taille : hauteur de l'arbre le plus fourni ;
    mois : de 1 pour janvier à 12 pour décembre ;
    part : de 0, un jeune plant, à 1, un arbre haut et fourni ;
    eclairer : fonction qui adapte une couleur à la lumière du moment.
    """

    painter.save()
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.translate(pied)
    painter.scale(taille, taille)

    # Ombre au sol, tirée vers la droite
    demi = 0.07 if part <= 0 else 0.13 + 0.13 * min(1.0, part)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(12, 24, 48, 46))
    painter.drawEllipse(QRectF(-demi * 0.80, -0.012, demi * 2.1, 0.050))

    pinceau = _Pinceau(painter, min(1.0, max(0.0, part)), random.Random(mois), eclairer)
    if part <= 0:
        _dessiner_jeune_plant(pinceau, mois)
    else:
        _ARBRES[mois](pinceau)

    painter.restore()
