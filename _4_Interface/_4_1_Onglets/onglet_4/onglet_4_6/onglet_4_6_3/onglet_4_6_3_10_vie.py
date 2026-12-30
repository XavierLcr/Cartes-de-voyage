################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_6/onglet_4_6_3                   #
# Onglet 4.6.3.10 – Vent, neige et petits animaux                              #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import math
import random

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QPainter

from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_2.onglet_4_6_2_2_lumiere import (
    Lumiere,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_3.onglet_4_6_3_2_trace import (
    Etape,
    Trace,
)
from _4_Interface._4_3_Dessins._4_3_2_Mer._4_3_2_00_outils import translucide
from _4_Interface._4_3_Dessins._4_3_7_Animaux._4_3_7_1_animaux_des_champs import (
    dessiner_animal,
)


# 1 -- Vie de la scène ---------------------------------------------------------


class Vie:
    """
    Tout ce qui bouge un peu dans la scène, sans distraire de la lecture.

    - Une brise penche à peine les arbres.
    - Quelques flocons tombent sur l'hiver, quelques pétales sur le printemps et
      quelques feuilles sur l'automne. L'été a son papillon, et ses lucioles la
      nuit.
    - De temps en temps, un seul petit animal traverse la carte.
    """

    # Ce qui tombe : nombre par mois affiché, départ et arrivée en parts de la
    # hauteur, durées de chute en secondes, couleurs
    CHUTES = {
        "hiver": (7, 0.00, 0.80, (11, 19), ("#FFFFFF",)),
        "printemps": (2, 0.50, 0.81, (9, 13), ("#F9B4CC", "#FFFFFF", "#F58FB4")),
        "automne": (2, 0.46, 0.81, (8, 12), ("#E8742E", "#F2B34C", "#C24A22")),
    }

    # Vitesse des animaux, en largeurs de carte par seconde
    VITESSES = {"renard": 0.075, "lapin": 0.085, "herisson": 0.034, "cane": 0.042}

    # Attente avant le premier animal, puis entre deux passages, en secondes
    PREMIER_PASSAGE = 5
    ATTENTE = (16, 32)

    def __init__(self) -> None:
        self._temps = 0.0
        self._animal = None
        self._sens = 1
        self._parcours = 0.0
        self._attente = self.PREMIER_PASSAGE

    def avancer(self, delta_s: float, nuit: float) -> None:
        """Fait avancer la scène."""

        self._temps += delta_s
        if self._animal:
            self._parcours += delta_s * self.VITESSES[self._animal]
            # Le chemin déborde de la carte : l'animal entre et sort en marchant
            if self._parcours >= 1:
                self._animal = None
                self._attente = random.uniform(*self.ATTENTE)
                return
        else:
            self._attente -= delta_s
            if self._attente <= 0:
                # La nuit, seuls sortent le renard et le hérisson
                noms = ["renard", "herisson"] + ["lapin", "cane"] * (nuit < 0.5)
                self._animal = random.choice(noms)
                self._sens = random.choice((-1, 1))
                self._parcours = 0.0

    def brise(self, rang: int) -> float:
        """Inclinaison d'un arbre ; la brise passe de l'un à l'autre."""

        t = self._temps - 0.35 * rang
        souffle = 0.65 + 0.35 * math.sin(0.23 * t)
        return 0.017 * souffle * (math.sin(1.05 * t) + 0.35 * math.sin(2.3 * t + rang))

    # 1.1 -- Météo -------------------------------------------------------------

    def dessiner_meteo(self, painter: QPainter, trace: Trace, palette: dict) -> None:
        """Dessine ce qui tombe ou vole dans chaque saison."""

        lumiere = Lumiere(palette)
        for etape in trace.etapes:
            painter.save()
            gauche, largeur = etape.cadre
            painter.setClipRect(
                QRectF(gauche, trace.rect.top(), largeur, trace.rect.height()),
                Qt.ClipOperation.IntersectClip,
            )
            painter.setPen(Qt.PenStyle.NoPen)
            if etape.saison == "ete":
                self._dessiner_papillon(painter, trace, etape, lumiere, palette["nuit"])
                self._dessiner_lucioles(painter, trace, etape, palette["nuit"])
            else:
                self._dessiner_chute(painter, trace, etape, lumiere)
            painter.restore()

    def _dessiner_chute(
        self, painter: QPainter, trace: Trace, etape: Etape, lumiere: Lumiere
    ) -> None:
        """Dessine les flocons, les pétales ou les feuilles d'une saison."""

        par_mois, haut, bas, durees, couleurs = self.CHUTES[etape.saison]
        gauche, largeur = etape.cadre
        h, neige = trace.rect.height(), etape.saison == "hiver"

        for i in range(par_mois * len(etape.rangs)):
            # Places et vitesses variées, mais toujours les mêmes
            a, b = (i * 0.618034 + 0.31) % 1, (i * 0.754878 + 0.17) % 1
            duree = durees[0] + (durees[1] - durees[0]) * b
            tour, t = divmod(self._temps / duree + a, 1)
            s = (b * 7.3 + tour * 0.377 + 0.06 * t) % 1
            balancement = math.sin(self._temps * (0.7 + 0.5 * a) + i)
            x = gauche + largeur * s + h * (0.012 if neige else 0.026) * balancement
            y = trace.y(haut + (bas - haut) * t)

            # Rien n'apparaît ni ne disparaît d'un coup
            presence = min(1.0, t / 0.10, (1 - t) / 0.12)
            couleur = lumiere.toile(couleurs[i % len(couleurs)])
            painter.setBrush(translucide(couleur, round(235 * presence)))
            if neige:
                rayon = h * (0.0036 + 0.0040 * a)
                painter.drawEllipse(QPointF(x, y), rayon, rayon)
                continue
            painter.save()
            painter.translate(x, y)
            painter.rotate(38 * balancement + 90 * a)
            cote = h * (0.0068 if etape.saison == "printemps" else 0.0092)
            painter.drawEllipse(QPointF(0, 0), cote, cote * 0.52)
            painter.restore()

    def _dessiner_papillon(
        self,
        painter: QPainter,
        trace: Trace,
        etape: Etape,
        lumiere: Lumiere,
        nuit: float,
    ) -> None:
        """Papillon qui butine au-dessus des coquelicots, le jour."""

        if nuit >= 0.95:
            return
        h, t = trace.rect.height(), self._temps
        gauche, largeur = etape.cadre
        centre = QPointF(
            gauche
            + largeur * (0.50 + 0.30 * math.sin(0.21 * t) + 0.08 * math.sin(0.9 * t)),
            trace.y(0.700 + 0.040 * math.sin(0.47 * t + 1) + 0.010 * math.sin(3.1 * t)),
        )
        battement = 0.35 + 0.65 * abs(math.sin(6.0 * t))
        painter.save()
        painter.translate(centre)
        painter.rotate(14 * math.cos(0.21 * t))
        alpha = round(255 * (1 - nuit))
        for cote in (-1, 1):
            for dy, large, haute, couleur in (
                (0.0050, 0.0070, 0.0060, "#F5A13B"),
                (-0.0045, 0.0095, 0.0080, "#FFC94D"),
            ):
                painter.setBrush(translucide(lumiere(couleur), alpha))
                painter.drawEllipse(
                    QPointF(cote * large * battement * h, dy * h),
                    large * battement * h,
                    haute * h,
                )
        painter.setBrush(translucide(lumiere("#4A3428"), alpha))
        painter.drawEllipse(QPointF(0, 0), h * 0.0020, h * 0.0095)
        painter.restore()

    def _dessiner_lucioles(
        self, painter: QPainter, trace: Trace, etape: Etape, nuit: float
    ) -> None:
        """Lucioles qui s'allument et s'éteignent doucement, la nuit."""

        if nuit <= 0.05:
            return
        h, t = trace.rect.height(), self._temps
        gauche, largeur = etape.cadre
        for i in range(4 * len(etape.rangs)):
            a, b = (i * 0.618034) % 1, (i * 0.754878 + 0.4) % 1
            eclat = max(0.0, math.sin(t * (0.6 + 0.5 * a) + 9 * b)) ** 1.5 * nuit
            centre = QPointF(
                gauche
                + largeur * (0.06 + 0.88 * a)
                + 0.025 * h * math.sin(0.4 * t + i),
                trace.y(0.63 + 0.17 * b + 0.018 * math.sin(0.55 * t + 2 * i)),
            )
            for rayon, alpha in ((0.0190, 45), (0.0105, 90), (0.0042, 255)):
                painter.setBrush(translucide("#F4FF9A", round(alpha * eclat)))
                painter.drawEllipse(centre, rayon * h, rayon * h)

    # 1.2 -- Petit animal ------------------------------------------------------

    def dessiner_animal(self, painter: QPainter, trace: Trace, palette: dict) -> None:
        """Dessine l'animal qui suit le chemin, s'il y en a un."""

        if not self._animal:
            return
        rect, taille = trace.rect, trace.rect.height() * 0.150
        chemin = self._parcours * (rect.width() + 1.6 * taille)
        depart = rect.left() if self._sens > 0 else rect.right()
        x = depart + self._sens * (chemin - 0.8 * taille)
        dessiner_animal(
            painter,
            self._animal,
            QPointF(x, trace.y_chemin(x) + rect.height() * 0.010),
            taille,
            chemin,
            self._sens,
            Lumiere(palette),
        )
