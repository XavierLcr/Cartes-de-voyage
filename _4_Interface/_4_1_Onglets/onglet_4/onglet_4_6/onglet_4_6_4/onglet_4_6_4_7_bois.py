################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_6/onglet_4_6_4                   #
# Onglet 4.6.4.7 – Vieux bois : planches irrégulières et rebord de chêne       #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import math
import random
from dataclasses import dataclass
from functools import lru_cache

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPainterPath, QPen, QRadialGradient

from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_4.onglet_4_6_4_2_scene import (
    LumiereDuSalon,
    Places,
)
from _4_Interface._4_3_Dessins._4_3_2_Mer._4_3_2_00_outils import (
    courbe,
    crayon,
    degrade_haut_bas,
    melanger,
    translucide,
)


# 1 -- Outils ------------------------------------------------------------------


def dessiner_ombre_posee(
    painter: QPainter, centre: QPointF, largeur: float, hauteur: float, alpha: int
) -> None:
    """Ombre douce d'un objet posé sur le rebord."""

    degrade = QRadialGradient(QPointF(0, 0), 1)
    degrade.setColorAt(0, translucide("#1A1030", alpha))
    degrade.setColorAt(0.65, translucide("#1A1030", round(alpha * 0.55)))
    degrade.setColorAt(1, translucide("#1A1030", 0))

    painter.save()
    painter.translate(centre)
    painter.scale(largeur, hauteur)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(degrade)
    painter.drawEllipse(QPointF(0, 0), 1, 1)
    painter.restore()


def bord_irregulier(
    depart: QPointF, arrivee: QPointF, ecart: float, pas: float, hasard: random.Random
) -> list[tuple]:
    """
    Points d'un bord taillé à la main, entre deux coins francs.

    ecart : ce dont le bord s'éloigne de la ligne droite ; pas : distance moyenne
    entre deux points.
    """

    dx, dy = arrivee.x() - depart.x(), arrivee.y() - depart.y()
    longueur = math.hypot(dx, dy)
    n = max(2, round(longueur / pas))
    points = [(depart.x(), depart.y())]
    for i in range(1, n):
        t = (i + hasard.uniform(-0.3, 0.3)) / n
        recul = hasard.uniform(-ecart, ecart)
        points.append(
            (
                depart.x() + dx * t - dy / longueur * recul,
                depart.y() + dy * t + dx / longueur * recul,
            )
        )
    return points + [(arrivee.x(), arrivee.y())]


def planche(
    zone: QRectF, ecart: float, graine: int, pas: float | None = None
) -> QPainterPath:
    """Contour d'une vieille pièce de bois : bords ondulés et coins usés."""

    hasard = random.Random(graine)
    pas = pas or 26 * ecart
    usure = [hasard.uniform(0.6, 1.8) * ecart for _ in range(4)]
    hg, hd, bd, bg = (
        QPointF(zone.left() + usure[0], zone.top() + usure[0] * 0.6),
        QPointF(zone.right() - usure[1], zone.top() + usure[1] * 0.6),
        QPointF(zone.right() - usure[2], zone.bottom() - usure[2] * 0.6),
        QPointF(zone.left() + usure[3], zone.bottom() - usure[3] * 0.6),
    )
    chemin = QPainterPath()
    for i, (debut, fin) in enumerate(((hg, hd), (hd, bd), (bd, bg), (bg, hg))):
        cote = courbe(bord_irregulier(debut, fin, ecart, pas, hasard))
        chemin = cote if i == 0 else chemin
        if i:
            chemin.connectPath(cote)
    chemin.closeSubpath()
    return chemin


# 2 -- Veines, nœuds et fentes -------------------------------------------------


@dataclass(frozen=True)
class Noeud:
    """Nœud du bois : son centre et son rayon, dans le repère de la planche."""

    x: float
    y: float
    rayon: float


def veiner_bois(
    painter: QPainter,
    zone: QRectF,
    unite: float,
    couleur: QColor,
    graine: int,
    noeuds: tuple[Noeud, ...] = (),
    debout: bool = False,
) -> None:
    """
    Trace les veines d'une planche, dans la longueur, autour de ses nœuds.

    debout : pour une planche verticale, sans nœud.
    """

    painter.save()
    painter.setClipRect(zone, Qt.ClipOperation.IntersectClip)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    if debout:
        painter.translate(zone.right(), zone.top())
        painter.rotate(90)
        zone = QRectF(0, 0, zone.height(), zone.width())

    for veine, alpha, epaisseur in _tracer_veines(
        zone.getRect(), unite, graine, noeuds
    ):
        painter.setPen(crayon(translucide(couleur, alpha), epaisseur))
        painter.drawPath(veine)
    for noeud in noeuds:
        _dessiner_noeud(painter, noeud, couleur, unite)
    painter.restore()


@lru_cache(maxsize=64)
def _tracer_veines(
    zone: tuple[float, float, float, float],
    unite: float,
    graine: int,
    noeuds: tuple[Noeud, ...],
) -> list[tuple[QPainterPath, int, float]]:
    """
    Tracé, opacité et épaisseur de chaque veine.

    Le tracé est gardé : quand la lumière change, seules les couleurs sont refaites.
    """

    hasard, zone = random.Random(graine), QRectF(*zone)

    # Une lente ondulation, commune à toutes les veines
    houle = [
        (hasard.uniform(0.6, 1.8), hasard.uniform(90, 210), hasard.uniform(0, math.tau))
        for _ in range(3)
    ]

    def hauteur(x: float, y: float) -> float:
        """Ordonnée d'une veine, écartée par les nœuds qu'elle rencontre."""

        y += sum(a * unite * math.sin(x / (l * unite) + p) for a, l, p in houle)
        for noeud in noeuds:
            ecart = (y - noeud.y) / noeud.rayon
            pres = math.exp(-(((x - noeud.x) / (2.6 * noeud.rayon)) ** 2))
            pousse = noeud.rayon * 1.15 * math.exp(-abs(ecart) / 1.7) * pres
            y += math.copysign(pousse, ecart)
        return y

    veines, y = [], zone.top() - 4 * unite
    while y < zone.bottom() + 4 * unite:
        # Certaines veines s'arrêtent avant le bout de la planche
        debut = zone.left() - hasard.uniform(0, 30) * unite
        fin = zone.right() + 5 * unite
        if hasard.random() < 0.35:
            debut = hasard.uniform(zone.left(), zone.right())
            fin = debut + hasard.uniform(40, 170) * unite
        n = max(2, round((fin - debut) / (9 * unite)))
        points = [debut + (fin - debut) * i / n for i in range(n + 1)]
        veines.append(
            (
                courbe([(x, hauteur(x, y)) for x in points]),
                hasard.randint(16, 62),
                hasard.uniform(0.35, 1.15) * unite,
            )
        )
        y += hasard.uniform(1.4, 3.4) * unite
    return veines


def _dessiner_noeud(
    painter: QPainter, noeud: Noeud, couleur: QColor, unite: float
) -> None:
    """Cœur sombre d'un nœud, et ses cernes."""

    r = noeud.rayon
    painter.save()
    painter.translate(noeud.x, noeud.y)
    painter.scale(1.5, 0.62)
    coeur = QRadialGradient(QPointF(0, 0), r)
    coeur.setColorAt(0, translucide(couleur, 190))
    coeur.setColorAt(0.45, translucide(couleur, 120))
    coeur.setColorAt(1, translucide(couleur, 0))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(coeur)
    painter.drawEllipse(QPointF(0, 0), r, r)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    for part, alpha in ((0.35, 150), (0.62, 105), (0.92, 70)):
        painter.setPen(crayon(translucide(couleur, alpha), 0.7 * unite))
        painter.drawEllipse(QPointF(0.05 * r, 0), part * r, part * r * 0.94)
    painter.restore()


def dessiner_fente(
    painter: QPainter, points: list[tuple], epaisseur: float, eclat: QColor
) -> None:
    """Fente qui s'affine à ses deux bouts, éclairée sur son bord du bas."""

    chemin = courbe(points)
    n = 26
    haut, bas = [], []
    for i in range(n + 1):
        t = i / n
        place = chemin.pointAtPercent(t)
        demi = epaisseur / 2 * math.sin(math.pi * t) ** 0.7
        haut.append((place.x(), place.y() - demi))
        bas.append((place.x(), place.y() + demi))
    fente = courbe(haut)
    fente.connectPath(courbe(bas[::-1]))
    fente.closeSubpath()
    painter.fillPath(fente.translated(0, epaisseur * 0.55), translucide(eclat, 95))
    painter.fillPath(fente, translucide("#25120E", 205))


# 3 -- Rebord de la fenêtre ----------------------------------------------------


class Rebord:
    """
    Vieux rebord de chêne, fait de deux planches épaisses.

    Son bord avant suit la forme de l'arbre ; les années lui ont laissé des nœuds,
    des fentes, des chevilles et la trace d'une tasse.
    """

    def __init__(self, places: Places, lumiere: LumiereDuSalon) -> None:
        self.places = places
        self.lumiere = lumiere
        self.u = places.unite
        rect = places.rect
        self.gauche, self.droite = rect.left(), rect.right()
        self.haut, self.bas = places.rebord, rect.bottom()

        # Bord avant du plateau, puis joint entre les deux planches
        hasard = random.Random(41)
        u, loin = self.u, 12 * self.u
        y = self.bas - 14 * u
        self.avant = bord_irregulier(
            QPointF(self.gauche - loin, y + u),
            QPointF(self.droite + loin, y - 0.5 * u),
            2.7 * u,
            37 * u,
            hasard,
        )
        y = self.haut + 0.40 * (y - self.haut)
        self.joint = bord_irregulier(
            QPointF(self.gauche - loin, y - u),
            QPointF(self.droite + loin, y + u),
            0.9 * u,
            52 * u,
            hasard,
        )

    def _place(self, part: float, profondeur: float) -> QPointF:
        """Point du plateau : part de la largeur, puis de la profondeur."""

        bas = self.bas - 14 * self.u
        return QPointF(
            self.gauche + part * (self.droite - self.gauche),
            self.haut + profondeur * (bas - self.haut),
        )

    def _noeud(self, part: float, profondeur: float, rayon: float) -> Noeud:
        place = self._place(part, profondeur)
        return Noeud(place.x(), place.y(), rayon * self.u)

    def dessiner(self, painter: QPainter) -> None:
        """Dessine le plateau, puis le chant qui lui fait face."""

        self._plateau(painter)
        self._chant(painter)
        self._soleil(painter)

    # 3.1 -- Plateau -----------------------------------------------------------

    def _plateau(self, painter: QPainter) -> None:
        """Dessus des deux planches, plus clair là où il est usé."""

        u, nuit = self.u, self.lumiere.nuit
        clair, moyen = self.lumiere["bois_clair"], self.lumiere["bois"]
        zone = QRectF(
            self.gauche, self.haut, self.droite - self.gauche, self.bas - self.haut
        )
        painter.fillRect(
            zone,
            degrade_haut_bas(
                zone.top(),
                zone.bottom() - 14 * u,
                (0, melanger(moyen, "#3A2230", 0.22)),
                (0.30, moyen),
                (0.42, melanger(clair, moyen, 0.35)),
                (0.85, clair),
                (1, melanger(clair, "#FFFFFF", 0.10 * (1 - nuit))),
            ),
        )

        # Taches claires de l'usure, et sombres de l'humidité
        hasard = random.Random(17)
        painter.setPen(Qt.PenStyle.NoPen)
        for _ in range(17):
            tache = "#FFF0D8" if hasard.random() < 0.55 else "#2E1712"
            centre = self._place(hasard.random(), hasard.uniform(0.15, 1.0))
            degrade = QRadialGradient(QPointF(0, 0), 1)
            alpha = hasard.randint(16, 42) * (1 - 0.45 * nuit)
            degrade.setColorAt(0, translucide(tache, round(alpha)))
            degrade.setColorAt(1, translucide(tache, 0))
            painter.save()
            painter.translate(centre)
            painter.scale(hasard.uniform(24, 70) * u, hasard.uniform(4, 11) * u)
            painter.setBrush(degrade)
            painter.drawEllipse(QPointF(0, 0), 1, 1)
            painter.restore()

        # Veines : chaque planche a les siennes
        joint = self._place(0, 0.40).y()
        encre = QColor("#54301F")
        veiner_bois(
            painter,
            QRectF(zone.left(), zone.top(), zone.width(), joint - zone.top()),
            u,
            encre,
            9,
            (self._noeud(0.475, 0.21, 4.0), self._noeud(0.955, 0.17, 3.2)),
        )
        veiner_bois(
            painter,
            QRectF(zone.left(), joint, zone.width(), zone.bottom() - joint),
            u,
            encre,
            23,
            (
                self._noeud(0.205, 0.84, 5.6),
                self._noeud(0.625, 0.86, 4.6),
                self._noeud(0.655, 0.72, 2.6),
            ),
        )

        # Joint, creusé par endroits
        reflet = melanger(clair, "#FFFFFF", 0.35 - 0.25 * nuit)
        ligne = courbe(self.joint)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(crayon(translucide(reflet, 130), 1.3 * u))
        painter.drawPath(ligne.translated(0, 1.5 * u))
        painter.setPen(crayon(translucide("#25120E", 200), 1.5 * u))
        painter.drawPath(ligne)
        for part, longueur in ((0.10, 46), (0.47, 60), (0.80, 38)):
            place = self._place(part, 0.40)
            points = [
                (place.x() + i * longueur * u / 4, self._y_joint(ligne, place.x(), i))
                for i in range(5)
            ]
            dessiner_fente(painter, points, 2.6 * u, reflet)

        # Fentes de séchage
        for part, profondeur, longueur, pente in (
            (0.02, 0.63, 74, 1.5),
            (0.50, 0.60, 58, -2.0),
            (0.83, 0.80, 92, 2.4),
            (0.33, 0.16, 50, 1.0),
        ):
            place = self._place(part, profondeur)
            points = [
                (
                    place.x() + i * longueur * u / 5,
                    place.y() + (pente * i / 5 + hasard.uniform(-0.7, 0.7)) * u,
                )
                for i in range(6)
            ]
            dessiner_fente(painter, points, 1.5 * u, reflet)

        # Chevilles de bois
        for part, profondeur in ((0.045, 0.20), (0.055, 0.86), (0.745, 0.19)):
            centre = self._place(part, profondeur)
            painter.setPen(crayon(translucide("#25120E", 170), 0.8 * u))
            painter.setBrush(translucide(melanger(moyen, "#3A2018", 0.35), 235))
            painter.drawEllipse(centre, 3.0 * u, 1.6 * u)

        # Rond laissé par une tasse
        rond = self._place(0.555, 0.67)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        for decalage, alpha, epaisseur in ((0, 58, 1.7), (0.8, 34, 0.8)):
            trait = QPen(translucide("#3A1A12", alpha), epaisseur * u)
            painter.setPen(trait)
            cadre = QRectF(0, 0, 40 * u, 10.5 * u)
            cadre.moveCenter(rond + QPointF(decalage, decalage) * u)
            painter.drawArc(cadre, 40 * 16, 285 * 16)

        # Ombre de la fenêtre, au fond du plateau
        painter.fillRect(
            QRectF(zone.left(), zone.top(), zone.width(), 8 * u),
            degrade_haut_bas(
                zone.top(),
                zone.top() + 8 * u,
                (0, translucide("#2A1626", 105)),
                (1, translucide("#2A1626", 0)),
            ),
        )

    def _y_joint(self, ligne: QPainterPath, x: float, rang: int) -> float:
        """Ordonnée du joint, un peu à droite de x."""

        largeur = self.joint[-1][0] - self.joint[0][0]
        part = (x + rang * 11 * self.u - self.joint[0][0]) / largeur
        return ligne.pointAtPercent(min(1.0, max(0.0, part))).y()

    # 3.2 -- Chant -------------------------------------------------------------

    def _chant(self, painter: QPainter) -> None:
        """Face avant du rebord, sous le bord ondulé du plateau."""

        u, nuit = self.u, self.lumiere.nuit
        clair, moyen, sombre = (
            self.lumiere[nom] for nom in ("bois_clair", "bois", "bois_ombre")
        )
        arete = courbe(self.avant)
        face = QPainterPath(arete)
        face.lineTo(self.droite + 12 * u, self.bas + 5 * u)
        face.lineTo(self.gauche - 12 * u, self.bas + 5 * u)
        face.closeSubpath()

        painter.fillPath(
            face,
            degrade_haut_bas(
                self.bas - 17 * u,
                self.bas,
                (0, melanger(moyen, sombre, 0.25)),
                (0.45, melanger(moyen, sombre, 0.62)),
                (1, melanger(sombre, "#20100E", 0.35)),
            ),
        )
        painter.save()
        painter.setClipPath(face, Qt.ClipOperation.IntersectClip)
        veiner_bois(
            painter,
            QRectF(self.gauche, self.bas - 18 * u, self.droite - self.gauche, 18 * u),
            u,
            QColor("#2E170F"),
            10,
            (
                Noeud(self._place(0.36, 0).x(), self.bas - 5 * u, 4.4 * u),
                Noeud(self._place(0.79, 0).x(), self.bas - 6 * u, 3.6 * u),
            ),
        )
        painter.setPen(crayon(translucide("#1C0B0A", 80), 3.4 * u))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(arete.translated(0, 2.6 * u))
        painter.restore()

        # Arête polie par les mains, entaillée à quelques endroits
        painter.setBrush(Qt.BrushStyle.NoBrush)
        poli = melanger(clair, "#FFFFFF", 0.42 - 0.24 * nuit)
        painter.setPen(crayon(translucide(poli, 215), 1.9 * u))
        painter.drawPath(arete)
        for part, penche, longueur in (
            (0.17, 1.5, 4.2),
            (0.19, 0.6, 2.6),
            (0.44, -1.6, 4.8),
            (0.71, 1.2, 3.4),
            (0.90, -0.8, 4.4),
        ):
            place = arete.pointAtPercent(part) - QPointF(0, 1.4 * u)
            entaille = [
                (place.x() + penche * t * u, place.y() + longueur * t * u)
                for t in (0, 0.5, 1)
            ]
            dessiner_fente(painter, entaille, 1.1 * u, poli)

    # 3.3 -- Lumière du jour ---------------------------------------------------

    def _soleil(self, painter: QPainter) -> None:
        """Soleil découpé par les petits carreaux de la fenêtre."""

        force = 1 - self.lumiere.nuit
        if force < 0.02:
            return
        lueur = translucide("#FFF3CF", round(62 * force))
        for gauche in (0.535, 0.625, 0.715):
            for haut, bas in ((0.04, 0.44), (0.50, 0.95)):
                # Les rayons partent vers la gauche en s'éloignant de la fenêtre
                coins = [
                    self._place(gauche - 0.10 * haut, haut),
                    self._place(gauche + 0.076 - 0.10 * haut, haut),
                    self._place(gauche + 0.076 - 0.10 * bas, bas),
                    self._place(gauche - 0.10 * bas, bas),
                ]
                carreau = QPainterPath(coins[0])
                for coin in coins[1:]:
                    carreau.lineTo(coin)
                carreau.closeSubpath()
                painter.fillPath(carreau, lueur)
