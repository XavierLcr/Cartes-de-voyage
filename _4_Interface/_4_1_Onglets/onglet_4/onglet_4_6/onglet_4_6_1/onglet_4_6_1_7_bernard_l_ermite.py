################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_6/onglet_4_6_1                   #
# Onglet 4.6.1.7 – Bernard-l'ermite caché parmi les coquillages de la plage    #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import math
import random

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QPainter, QPixmap

from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_1.onglet_4_6_1_4_sable import (
    SableEtDecorMarin,
    _avancee,
    _lisser,
)
from _4_Interface._4_3_Dessins._4_3_2_Mer._4_3_2_14_bernard_l_ermite import (
    PIEDS,
    _dessiner_bernard,
    projeter,
)


# 1 -- Classe du bernard-l'ermite ----------------------------------------------


class BernardLErmite:
    """
    Un coquillage de la plage qui n'en est pas tout à fait un.

    Au repos, rien ne le distingue des autres. De temps en temps, il sort les
    yeux, regarde autour de lui, puis va se poser un peu plus loin sur le sable
    sec, en contournant ce qui s'y trouve.

    Les longueurs sont comptées en tailles de coquillage.
    """

    # Attente avant la première sortie, puis entre deux sorties, en secondes
    PREMIERE_SORTIE = 5
    ATTENTE = (15, 30)

    VITESSE = 0.85  # par seconde
    VITESSE_ROTATION = 1.9  # radians par seconde
    DUREE_SORTIE = 2.4  # les yeux, un temps d'arrêt, puis le corps
    DUREE_PAS = 0.16

    # Il marche un peu tourné vers nous, plutôt que de profil
    CAP = 0.38

    def __init__(self, sable: SableEtDecorMarin) -> None:
        self._sable = sable

        # Il se promène de la dune au bord de l'eau, en largeurs de carte
        self._zone = (0.08, sable.sur_pente(0.37))

        # Place en parts de la carte, pour suivre ses changements de taille
        logis = sable.logis_bernard
        self._place = sable.point_plage(
            QRectF(0, 0, 1, 1), logis["x"], logis["profondeur"]
        )
        self._destination = self._place
        self._taille = logis["taille"]
        self._couleur = logis["couleur"]
        self._angle = logis["angle"]

        self._etape = "repos"
        self._horloge = 0.0  # temps passé dans l'étape
        self._attente = self.PREMIERE_SORTIE
        self._temps = 0.0

        # Posture : ce qui dépasse de la coquille, et la direction du regard
        self._yeux = self._corps = 0.0
        self._cap_marche = random.choice((self.CAP, math.pi - self.CAP))
        self._cap = self._cap_repos()
        self._cap_depart = self._cap
        self._vitesse = 0.0
        self._chemin = 0.0

        # Pattes : position, avancée du pas en cours (None si elle est posée) et
        # position au début de ce pas
        self._pieds = self._pieds_au_repos()
        self._pas = [None] * len(PIEDS)
        self._departs = self._pieds_au_repos()

        self._image = None
        self._cle_image = None

    # 1.1 -- Posture -----------------------------------------------------------

    def _cap_repos(self) -> float:
        """De profil, comme les autres coquillages."""

        return 0.0 if self._cap_marche < math.pi / 2 else math.pi

    def _pieds_au_repos(self) -> list[QPointF]:
        return [projeter(*pied, 0, self._cap) for pied in PIEDS]

    def _sortir(self, t: float) -> None:
        """Posture t secondes après le début d'une sortie."""

        self._yeux = _lisser(_avancee(0.0, 0.5, t))
        self._corps = _lisser(_avancee(1.3, self.DUREE_SORTIE, t))
        repos = self._cap_repos()
        self._cap = repos + (self._cap_marche - repos) * self._corps
        self._pieds = self._pieds_au_repos()

    def _changer(self, etape: str) -> None:
        self._etape, self._horloge = etape, 0.0

    # 1.2 -- Animation ---------------------------------------------------------

    def avancer(self, delta_s: float, rect: QRectF) -> None:
        """Fait vivre l'animal. rect : place de la carte."""

        self._temps += delta_s
        self._horloge += delta_s
        t = self._horloge

        if self._etape == "repos":
            if t >= self._attente:
                self._attente = random.uniform(*self.ATTENTE)
                destination = self._choisir_destination(rect)
                if destination is None:
                    self._changer("repos")
                else:
                    self._destination = destination
                    self._changer("sortie")

        elif self._etape == "sortie":
            self._sortir(t)
            if t >= self.DUREE_SORTIE:
                self._cap_depart = self._cap
                a_gauche = self._destination.x() < self._place.x()
                self._cap_marche = self.CAP if a_gauche else math.pi - self.CAP
                self._changer("demi-tour")

        elif self._etape == "demi-tour":
            ecart = self._cap_marche - self._cap_depart
            duree = abs(ecart) / self.VITESSE_ROTATION
            avancee = _lisser(min(1.0, t / duree)) if duree else 1.0
            self._cap = self._cap_depart + ecart * avancee
            self._bouger_pattes(delta_s, QPointF(0, 0), seuil=0.10)
            if avancee >= 1:
                self._changer("marche")

        elif self._etape == "marche":
            self._marcher(delta_s, rect)

        elif self._etape == "arrivee":
            # Il ramène ses pattes sous lui avant de rentrer
            self._bouger_pattes(delta_s, QPointF(0, 0), seuil=0.02)
            if t >= 0.9:
                self._angle = random.uniform(-38, 38)
                self._changer("retour")

        elif self._etape == "retour":
            self._sortir(self.DUREE_SORTIE - t)
            if t >= self.DUREE_SORTIE:
                self._changer("repos")

    def _marcher(self, delta_s: float, rect: QRectF) -> None:
        """Avance vers la destination, en ralentissant à l'approche."""

        taille = self._taille * min(rect.width(), rect.height())
        reste = self._destination - self._place
        reste = QPointF(reste.x() * rect.width(), reste.y() * rect.height()) / taille
        distance = math.hypot(reste.x(), reste.y())

        voulue = self.VITESSE * min(1.0, 0.15 + distance / 0.4)
        self._vitesse += (voulue - self._vitesse) * min(1.0, 6 * delta_s)
        pas = self._vitesse * delta_s
        if pas >= distance:
            self._place = self._destination
            self._vitesse = 0.0
            self._bouger_pattes(delta_s, reste, seuil=0.16)
            self._changer("arrivee")
            return

        avance = reste * (pas / distance)
        self._chemin += pas
        self._place = self._place + QPointF(
            avance.x() * taille / rect.width(), avance.y() * taille / rect.height()
        )
        elan = reste * (0.12 * self._vitesse / self.VITESSE / distance)
        self._bouger_pattes(delta_s, avance, seuil=0.16, elan=elan)

    def _bouger_pattes(
        self,
        delta_s: float,
        avance: QPointF,
        seuil: float,
        elan: QPointF = QPointF(0, 0),
    ) -> None:
        """
        Déplace les pattes quand le corps se déplace de ``avance``.

        Une patte posée ne glisse pas : elle reste où elle est sur le sable
        jusqu'à être trop loin de sa place (seuil), puis fait un pas. Les
        pattes marchent deux par deux, jamais les quatre à la fois.
        """

        for i, repos in enumerate(self._pieds_au_repos()):
            cible = repos + elan
            self._pieds[i] -= avance
            self._departs[i] -= avance

            if self._pas[i] is None:
                autres = (1, 2) if i in (0, 3) else (0, 3)
                ecart = cible - self._pieds[i]
                if math.hypot(ecart.x(), ecart.y()) <= seuil or any(
                    self._pas[j] is not None for j in autres
                ):
                    continue
                self._pas[i] = 0.0
                self._departs[i] = QPointF(self._pieds[i])

            self._pas[i] += delta_s / self.DUREE_PAS
            t = min(1.0, self._pas[i])
            self._pieds[i] = (
                self._departs[i]
                + (cible - self._departs[i]) * _lisser(t)
                - QPointF(0, 0.10 * math.sin(math.pi * t))
            )
            if t >= 1:
                self._pieds[i] = cible
                self._pas[i] = None

    def _choisir_destination(self, rect: QRectF) -> QPointF | None:
        """
        Choisit une place libre, au bout d'un chemin libre.

        Renvoie None s'il est coincé entre deux coquillages.
        """

        taille = self._taille * min(rect.width(), rect.height())
        depart = self._point(rect)
        trouvees = []

        for _ in range(150):
            arrivee = self._sable.point_plage(
                rect, random.uniform(*self._zone), random.uniform(0.10, 0.90)
            )
            trajet = arrivee - depart
            distance = math.hypot(trajet.x(), trajet.y())

            # Il marche droit devant lui : pas de trajet trop raide
            if distance < 1.5 * taille or abs(trajet.y()) > 0.8 * abs(trajet.x()):
                continue

            # Un peu de place en plus au bout, pour ses pinces
            total = 1 + 0.25 * taille / distance
            if all(
                self._sable.place_libre(
                    rect, depart + trajet * (total * i / 14), taille * 0.50, marge=2
                )
                for i in range(1, 15)
            ):
                trouvees.append((distance, arrivee))
                if len(trouvees) == 3:
                    break

        if not trouvees:
            return None
        _, arrivee = max(trouvees, key=lambda place: place[0])
        return QPointF(
            (arrivee.x() - rect.left()) / rect.width(),
            (arrivee.y() - rect.top()) / rect.height(),
        )

    # 1.3 -- Rendu -------------------------------------------------------------

    def _point(self, rect: QRectF) -> QPointF:
        """Place du bernard-l'ermite dans le panneau."""
        return QPointF(
            rect.left() + rect.width() * self._place.x(),
            rect.top() + rect.height() * self._place.y(),
        )

    def dessiner(self, painter: QPainter, rect: QRectF, palette: dict) -> None:
        """Dessine l'animal, ou son coquillage quand il s'y cache."""

        ratio = painter.device().devicePixelRatioF()
        taille = self._taille * min(rect.width(), rect.height())
        centre = self._point(rect)
        voile = self._sable.voile(self._place.x(), palette)

        # L'image tombe sur un pixel entier, et le dessin garde sa place exacte
        # à l'intérieur : la marche est fluide et le trait reste net
        demi = taille * 1.15
        coin = QPointF(
            math.floor((centre.x() - demi) * ratio) / ratio,
            math.floor((centre.y() - demi) * ratio) / ratio,
        )

        cle = (centre.x(), centre.y(), taille, ratio, voile, palette["mer_bas"].rgba())
        if self._etape != "repos" or self._cle_image != cle:
            cote = math.ceil(2 * demi * ratio) + 2
            image = QPixmap(cote, cote)
            image.setDevicePixelRatio(ratio)
            image.fill(Qt.GlobalColor.transparent)
            pinceau = QPainter(image)
            tangage = 2.5 * math.sin(20 * self._chemin) * self._vitesse / self.VITESSE
            _dessiner_bernard(
                pinceau,
                centre - coin,
                taille,
                self._couleur,
                self._cap,
                yeux=self._yeux,
                corps=self._corps,
                pieds=self._pieds,
                angle_deg=self._angle * (1 - self._corps) + tangage,
                temps=self._temps,
            )
            self._sable.voiler(pinceau, cote / ratio, palette, voile)
            self._image = image
            self._cle_image = cle if self._etape == "repos" else None

        painter.drawPixmap(coin, self._image)
