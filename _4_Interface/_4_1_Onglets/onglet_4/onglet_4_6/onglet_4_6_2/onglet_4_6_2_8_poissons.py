################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_6/onglet_4_6_2                   #
# Onglet 4.6.2.8 – Poissons qui viennent à la surface ou sautent               #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import math
import random
from collections.abc import Callable
from dataclasses import dataclass, field

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QLinearGradient, QPainter

from _0_Utilitaires._0_02_couleurs import avec_alpha
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_2.onglet_4_6_2_2_lumiere import (
    Lumiere,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_2.onglet_4_6_2_4_mer import (
    Mer,
)
from _4_Interface._4_3_Dessins._4_3_0_outils import crayon, ruban
from _4_Interface._4_3_Dessins._4_3_2_Mer._4_3_2_15_mulet import (
    dessiner_mulet,
    dessiner_ombre_mulet,
    inclinaison_mulet,
)


# 1 -- Passage d'un poisson ----------------------------------------------------


@dataclass
class Passage:
    """Un poisson qui se montre, puis s'en va."""

    saute: bool
    plan: str  # "loin" ou "pres", derrière ou devant la route du voilier
    x: float  # départ du saut ou de la nage, en part de la largeur
    sens: int
    age: float = 0.0
    gouttes: list = field(default_factory=list)


# 2 -- Classe des poissons -----------------------------------------------------


class Poissons:
    """
    De temps en temps, un mulet s'approche de la surface ou saute hors de l'eau.

    Il n'y en a jamais plus d'un à la fois. Avant de se montrer, il s'assure que
    l'eau restera libre jusqu'à son départ : ni voilier, ni bouée, ni pancarte,
    ni ponton sur son chemin. Sinon, il attend.
    """

    # Attente avant le premier poisson, puis entre deux, en secondes
    PREMIER_S = (4, 8)
    ATTENTE_S = (9, 20)
    NOUVEL_ESSAI_S = 1.0

    # Hauteur sur la carte et longueur du poisson, à chaque distance
    PLANS = {"loin": (0.425, 0.054), "pres": (0.578, 0.080)}

    # Saut : durées de l'approche, du vol et du retour au calme, en secondes
    APPROCHE_S, VOL_S, CALME_S = 1.7, 1.15, 2.3
    # Longueurs parcourues avant, pendant et après le vol, et sa hauteur, en
    # longueurs de poisson
    ELAN, PORTEE, FUITE, HAUTEUR = 0.7, 2.1, 0.5, 0.95

    # Nage au ras de l'eau : durée, et longueurs parcourues
    NAGE_S, PARCOURS = 5.2, 2.4

    def __init__(self) -> None:
        self._hasard = random.Random()
        self.reposer()

    def reposer(self) -> None:
        """Fait partir le poisson, et attend le prochain."""

        self._passage = None
        self._attente = self._hasard.uniform(*self.PREMIER_S)

    # 2.1 -- Temps -------------------------------------------------------------

    def _duree(self, passage: Passage) -> float:
        """Durée d'un passage, en secondes."""
        if passage.saute:
            return self.APPROCHE_S + self.VOL_S + self.CALME_S
        return self.NAGE_S

    def avancer(
        self, delta_s: float, rect: QRectF, cote: float, eau_libre: Callable
    ) -> None:
        """
        Fait vivre le poisson en cours, ou en cherche un nouveau.

        eau_libre(plan, y, emprise, sommet, duree_s) : dit si rien ne gênera un
            poisson entre deux abscisses, jusqu'à une certaine hauteur.
        """

        if self._passage:
            self._passage.age += delta_s
            if self._passage.age >= self._duree(self._passage):
                self._passage = None
                self._attente = self._hasard.uniform(*self.ATTENTE_S)
            return

        self._attente -= delta_s
        if self._attente > 0:
            return
        # L'eau est plus encombrée près du quai : on y cherche une place d'abord
        plans = ("pres", "loin") if self._hasard.random() < 0.6 else ("loin",)
        for plan in plans:
            for _ in range(16):
                passage = self._tirer(plan)
                place = self._place(passage, rect, cote)
                if eau_libre(*place, self._duree(passage)):
                    self._passage = passage
                    return
        self._attente = self.NOUVEL_ESSAI_S

    def _tirer(self, plan: str) -> Passage:
        """Poisson pris au hasard, à une distance donnée."""

        hasard = self._hasard
        # Gouttes : départ ou retour, vitesses, taille et retard
        gouttes = [
            (
                i % 5 < 3,
                hasard.uniform(-1.0, 1.0),
                hasard.uniform(0.8, 2.4),
                hasard.uniform(0.014, 0.036),
                hasard.uniform(0.0, 0.10),
            )
            for i in range(32)
        ]
        return Passage(
            saute=hasard.random() < 0.65,
            plan=plan,
            x=hasard.uniform(0.04, 0.96),
            sens=hasard.choice((-1, 1)),
            gouttes=gouttes,
        )

    def _place(
        self, passage: Passage, rect: QRectF, cote: float
    ) -> tuple[str, float, tuple[float, float], float]:
        """Plan, ordonnée de l'eau, abscisses et point le plus haut du passage."""

        y, taille = self.PLANS[passage.plan]
        taille *= cote
        if passage.saute:
            debut, fin, haut = -self.ELAN, self.PORTEE + self.FUITE, self.HAUTEUR + 0.6
        else:
            debut, fin, haut = 0.0, self.PARCOURS, 0.3
        depart = rect.left() + rect.width() * passage.x
        bouts = [
            depart + passage.sens * taille * (debut - 0.6),
            depart + passage.sens * taille * (fin + 0.6),
        ]
        eau = rect.top() + rect.height() * y
        return passage.plan, eau, (min(bouts), max(bouts)), eau - haut * taille

    # 2.2 -- Rendu -------------------------------------------------------------

    def dessiner(
        self,
        painter: QPainter,
        rect: QRectF,
        cote: float,
        palette: dict,
        mer: Mer,
        plan: str,
    ) -> None:
        """Dessine le poisson, s'il y en a un à cette distance."""

        passage = self._passage
        if not passage or passage.plan != plan:
            return

        painter.save()
        y, taille = self.PLANS[plan]
        dessin = self._dessiner_saut if passage.saute else self._dessiner_nage
        dessin(painter, rect, palette, mer, passage, y, taille * cote)
        painter.restore()

    def _dessiner_saut(
        self,
        painter: QPainter,
        rect: QRectF,
        palette: dict,
        mer: Mer,
        passage: Passage,
        y: float,
        taille: float,
    ) -> None:
        """Ombre qui approche, saut, gerbes d'eau et ronds dans l'eau."""

        sens, depart = passage.sens, rect.left() + rect.width() * passage.x
        vol = passage.age - self.APPROCHE_S

        def x_apres(longueurs: float) -> float:
            return depart + sens * taille * longueurs

        # Ombre sous l'eau, avant et après
        if vol < 0:
            t = 1 + vol / self.APPROCHE_S
            self._ombre(
                painter,
                rect,
                mer,
                y,
                x_apres(-self.ELAN * (1 - t**1.4)),
                taille,
                sens,
                t,
            )
        elif vol > self.VOL_S:
            t = min(1.0, (vol - self.VOL_S) / 1.2)
            x = x_apres(self.PORTEE + self.FUITE * (1 - (1 - t) ** 2))
            self._ombre(painter, rect, mer, y, x, taille, sens, 1 - t)

        # Ronds dans l'eau, là où il sort et là où il replonge
        for instant, longueurs in ((0.0, 0.10), (self.VOL_S, self.PORTEE - 0.10)):
            self._ronds(
                painter,
                rect,
                palette,
                mer,
                y,
                x_apres(longueurs),
                taille,
                vol - instant,
            )

        if 0 <= vol <= self.VOL_S:
            u = vol / self.VOL_S
            x = x_apres(self.PORTEE * u)
            eau = mer.surface(rect, y, x)
            # Il part d'un peu sous la surface, et y revient
            fond, montee = 0.34, self.HAUTEUR + 0.34
            hauteur = montee * 4 * u * (1 - u) - fond
            pente = -montee * 4 * (1 - 2 * u)
            angle = max(-58.0, min(58.0, inclinaison_mulet(self.PORTEE, pente)))
            painter.save()
            painter.setClipPath(
                mer.hors_de_l_eau(rect, y, x - taille, x + taille, 0.0),
                Qt.ClipOperation.IntersectClip,
            )
            dessiner_mulet(
                painter,
                QPointF(x, eau - hauteur * taille),
                taille,
                sens,
                angle=angle,
                cambrure=0.02 + 0.10 * math.sin(math.pi * u),
                eclairer=Lumiere(palette).toile,
            )
            painter.restore()

        self._gerbes(painter, rect, palette, mer, passage, y, taille, vol)

    def _dessiner_nage(
        self,
        painter: QPainter,
        rect: QRectF,
        palette: dict,
        mer: Mer,
        passage: Passage,
        y: float,
        taille: float,
    ) -> None:
        """Mulet qui monte, montre son dos au ras de l'eau, puis redescend."""

        t = passage.age / self.NAGE_S
        sens = passage.sens
        x = rect.left() + rect.width() * passage.x + sens * taille * self.PARCOURS * t
        eau = mer.surface(rect, y, x)

        # 0 sous l'eau, 1 quand le dos affleure
        montee = min(1.0, max(0.0, math.sin(math.pi * t) * 1.7 - 0.45))
        montee = montee * montee * (3 - 2 * montee)
        presence = min(1.0, t / 0.22, (1 - t) / 0.22)
        self._ombre(painter, rect, mer, y, x, taille, sens, presence)

        # Rides qui s'ouvrent en V derrière lui, et se fondent dans l'eau
        for rang, (ecart, longueur) in enumerate(((-0.10, 1.10), (0.16, 1.25))):
            avant = x + sens * taille * 0.22
            arriere = avant - sens * taille * longueur
            fondu = QLinearGradient(avant, 0, arriere, 0)
            fondu.setColorAt(0.0, avec_alpha(palette["ecume"], round(165 * montee)))
            fondu.setColorAt(1.0, avec_alpha(palette["ecume"], 0))
            onde = 0.018 * math.sin(4.0 * passage.age + 2 * rang)
            painter.fillPath(
                ruban(
                    [
                        (avant, eau + taille * 0.02),
                        (
                            (avant + arriere) / 2,
                            eau + taille * (0.02 + 0.62 * ecart + onde),
                        ),
                        (arriere, eau + taille * (0.02 + ecart)),
                    ],
                    [taille * 0.012, taille * 0.034, taille * 0.014],
                ),
                fondu,
            )

        painter.save()
        painter.setClipPath(
            mer.hors_de_l_eau(rect, y, x - taille, x + taille, 0.0),
            Qt.ClipOperation.IntersectClip,
        )
        dessiner_mulet(
            painter,
            QPointF(x, eau + taille * (0.32 - 0.33 * montee)),
            taille,
            sens,
            angle=-5.0 * math.cos(math.pi * t),
            eclairer=Lumiere(palette).toile,
        )
        painter.restore()

    # 2.3 -- Ombre, ronds et gerbes --------------------------------------------

    @staticmethod
    def _ombre(
        painter: QPainter,
        rect: QRectF,
        mer: Mer,
        y: float,
        x: float,
        taille: float,
        sens: int,
        presence: float,
    ) -> None:
        """Silhouette du poisson sous l'eau, d'autant plus nette qu'il est haut."""

        profondeur = 0.13 + 0.16 * (1 - presence)
        dessiner_ombre_mulet(
            painter,
            QPointF(x, mer.surface(rect, y, x) + taille * profondeur),
            taille,
            sens,
            avec_alpha("#06203A", round(105 * presence)),
        )

    @staticmethod
    def _ronds(
        painter: QPainter,
        rect: QRectF,
        palette: dict,
        mer: Mer,
        y: float,
        x: float,
        taille: float,
        age: float,
    ) -> None:
        """Ronds qui s'élargissent sur l'eau et s'effacent."""

        if age < 0:
            return
        centre = QPointF(x, mer.surface(rect, y, x) + taille * 0.03)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        for retard, force in ((0.0, 210), (0.35, 150), (0.75, 90)):
            t = (age - retard) / 2.0
            if not 0 < t < 1:
                continue
            rayon = taille * (0.12 + 0.95 * t**0.7)
            painter.setPen(
                crayon(
                    avec_alpha(palette["ecume"], round(force * (1 - t) ** 1.5)),
                    taille * (0.036 - 0.018 * t),
                )
            )
            painter.drawEllipse(centre, rayon, rayon * 0.27)

    def _gerbes(
        self,
        painter: QPainter,
        rect: QRectF,
        palette: dict,
        mer: Mer,
        passage: Passage,
        y: float,
        taille: float,
        vol: float,
    ) -> None:
        """Gouttes projetées au départ, et davantage au retour dans l'eau."""

        depart = rect.left() + rect.width() * passage.x
        painter.setPen(Qt.PenStyle.NoPen)
        for retour, vx, vy, rayon, retard in passage.gouttes:
            age = vol - retard - (self.VOL_S - 0.06 if retour else 0.02)
            if age < 0:
                continue
            place = self.PORTEE - 0.10 if retour else 0.10
            hauteur = vy * age - 3.6 * age * age
            if hauteur < -0.02:
                continue
            x = depart + passage.sens * taille * (
                place + 0.10 * vx + (0.20 + 1.25 * vx) * age
            )
            fondu = min(1.0, 0.25 + hauteur / 0.10)
            painter.setBrush(avec_alpha(palette["ecume"], round(235 * fondu)))
            painter.drawEllipse(
                QPointF(x, mer.surface(rect, y, x) - hauteur * taille),
                rayon * taille,
                rayon * taille * 1.15,
            )
