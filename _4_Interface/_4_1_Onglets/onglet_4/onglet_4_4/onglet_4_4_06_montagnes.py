################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_4                                #
# Onglet 4.4.6 – Classe des montagnes                                          #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math
import random

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPolygonF

from _0_Utilitaires._0_3_fonctions_utiles_pyqt6 import _QColor_avec_alpha
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_4.onglet_4_4_10_outils import (
    degrade_vertical,
    melanger,
)


# 1 -- Classe de montagnes -----------------------------------------------------


class Montagnes:
    """
    Dessine plusieurs chaînes de montagnes, puis des collines boisées.

    Les chaînes éloignées se fondent dans la brume, les plus proches sont plus
    foncées. Le relief est généré une seule fois, en proportions de la scène.
    """

    def __init__(
        self,
        proportion_hauteur: float = 0.32,
        n_couches: int = 3,
        graine: float | int = 24,
    ):

        self.proportion_hauteur = proportion_hauteur

        rng = random.Random(graine)

        self.chaines = [
            self._generer_chaine(rng, i / max(1, n_couches - 1))
            for i in range(n_couches)
        ]
        self.collines = self._generer_collines(rng)

    # 1.1 -- Relief ------------------------------------------------------------

    @staticmethod
    def _generer_chaine(rng: random.Random, profondeur: float) -> dict:
        """
        Génère une crête et les versants à l'ombre.

        profondeur : 0 pour la chaîne éloignée, 1 pour la chaîne proche.
        Les points sont des couples (x, hauteur), entre 0 et 1.
        """

        n = 7 + round(2 * profondeur)
        haut = 0.98 - 0.36 * profondeur
        reperes = []

        # Alternance de sommets et de cols
        for i in range(2 * n + 1):
            sommet = i % 2 == 1
            x = (i - 0.5) / (2 * n - 1) + rng.uniform(-0.018, 0.018)
            hauteur = haut * (
                rng.uniform(0.68, 1.0) if sommet else rng.uniform(0.34, 0.56)
            )
            reperes.append((x, hauteur, sommet))

        def briser(a, b, ampleur, niveau):
            # Ligne brisée de plus en plus finement entre deux repères
            if niveau == 0:
                return [b]
            milieu = (
                (a[0] + b[0]) / 2 + rng.uniform(-0.12, 0.12) * (b[0] - a[0]),
                (a[1] + b[1]) / 2 + rng.uniform(-ampleur, ampleur),
            )
            return briser(a, milieu, ampleur * 0.5, niveau - 1) + briser(
                milieu, b, ampleur * 0.5, niveau - 1
            )

        crete = [reperes[0][:2]]
        versants = []

        for a, b in zip(reperes, reperes[1:]):
            troncon = briser(a[:2], b[:2], 0.045, 3)

            # Versant droit d'un sommet : à l'ombre, limité par une arête
            if a[2]:
                arete = [a[:2]]
                n_ressauts = 6
                for k in range(1, n_ressauts + 1):
                    derive = 0.012 * k + (0.012 if k % 2 else -0.010)
                    arete.append(
                        (
                            a[0] + derive * rng.uniform(0.7, 1.3),
                            a[1] * (1 - k / n_ressauts),
                        )
                    )
                versants.append([a[:2]] + troncon + [(b[0] + 0.02, 0.0)] + arete[:0:-1])

            crete += troncon

        return {"crete": crete, "versants": versants, "profondeur": profondeur}

    @staticmethod
    def _generer_collines(rng: random.Random) -> dict:
        """Génère les collines du premier plan et leurs arbres."""

        phases = [rng.uniform(0, 2 * math.pi) for _ in range(3)]

        def hauteur(x):
            return (
                0.165
                + 0.050 * math.sin(7.0 * x + phases[0])
                + 0.026 * math.sin(15.0 * x + phases[1])
                + 0.010 * math.sin(37.0 * x + phases[2])
            )

        crete = [(i / 90, hauteur(i / 90)) for i in range(91)]

        arbres = []
        for _ in range(150):
            x = rng.random()
            niveau = rng.uniform(0.15, 0.98)
            arbres.append(
                (x, hauteur(x) * niveau, rng.uniform(0.010, 0.020) * (1.5 - niveau / 2))
            )
        arbres.sort(key=lambda arbre: -arbre[1])

        return {"crete": crete, "arbres": arbres}

    # 1.2 -- Dessin d'une chaîne -----------------------------------------------

    @staticmethod
    def _placer(rect: QRectF, points: list) -> QPolygonF:
        """Convertit des couples (x, hauteur) en polygone de la scène."""

        return QPolygonF(
            [
                QPointF(
                    rect.left() + x * rect.width(), rect.bottom() - h * rect.height()
                )
                for x, h in points
            ]
        )

    def _dessiner_chaine(
        self, painter: QPainter, rect: QRectF, chaine: dict, theme
    ) -> None:
        """Dessine une chaîne : versants éclairés, versants à l'ombre, brume."""

        brume = theme.couleur("ciel_bas")
        couleur = melanger(
            theme.couleur("montagne_loin"),
            theme.couleur("montagne_proche"),
            chaine["profondeur"],
        )
        crete = chaine["crete"]
        bas = 0.62 - 0.22 * chaine["profondeur"]

        def versant(teinte: QColor):
            # La brume monte du pied de la chaîne
            return degrade_vertical(
                rect,
                (0.0, teinte),
                (0.35, teinte),
                (1.0, melanger(teinte, brume, bas)),
            )

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(versant(melanger(couleur, theme.couleur("astre"), 0.16)))
        painter.drawPolygon(
            self._placer(rect, [(crete[0][0], 0), *crete, (crete[-1][0], 0)])
        )

        painter.setBrush(versant(melanger(couleur, "#1C2233", 0.13)))
        for points in chaine["versants"]:
            painter.drawPolygon(self._placer(rect, points), Qt.FillRule.WindingFill)

    # 1.3 -- Collines ----------------------------------------------------------

    def _dessiner_collines(self, painter: QPainter, rect: QRectF, theme) -> None:
        """Dessine les collines et leurs bosquets d'oliviers."""

        teinte = melanger(
            theme.couleur("montagne_proche"), theme.couleur("herbe"), 0.55
        )
        crete = self.collines["crete"]

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(
            degrade_vertical(
                QRectF(
                    rect.left(),
                    rect.bottom() - rect.height() * 0.25,
                    rect.width(),
                    rect.height() * 0.25,
                ),
                (0.0, melanger(teinte, theme.couleur("astre"), 0.12)),
                (1.0, melanger(teinte, theme.couleur("ciel_bas"), 0.25)),
            )
        )
        painter.drawPolygon(self._placer(rect, [(0, 0), *crete, (1, 0)]))

        sombre = melanger(teinte, "#1B2A20", 0.38)
        clair = melanger(teinte, theme.couleur("astre"), 0.16)

        for x, h, taille in self.collines["arbres"]:
            rayon = taille * rect.height()
            centre = QPointF(
                rect.left() + x * rect.width(), rect.bottom() - h * rect.height()
            )
            painter.setBrush(sombre)
            painter.drawEllipse(centre, rayon * 1.35, rayon)
            painter.setBrush(_QColor_avec_alpha(clair, 150))
            painter.drawEllipse(
                centre - QPointF(rayon * 0.4, rayon * 0.35), rayon * 0.7, rayon * 0.5
            )

    # 1.4 -- Dessin principal --------------------------------------------------

    def dessiner(
        self,
        painter: QPainter,
        rect_scene: QRectF,
        theme,
        proportion_sol: float = 0.40,
    ) -> None:
        """Dessine toutes les chaînes, de la plus lointaine à la plus proche."""

        # La base des montagnes correspond au début du sol
        y_sol = rect_scene.bottom() - rect_scene.height() * proportion_sol
        hauteur = rect_scene.height() * self.proportion_hauteur
        rect = QRectF(rect_scene.left(), y_sol - hauteur, rect_scene.width(), hauteur)

        painter.save()
        painter.setClipRect(QRectF(rect_scene.topLeft(), QPointF(rect.right(), y_sol)))

        for chaine in self.chaines:
            self._dessiner_chaine(painter, rect, chaine, theme)

        self._dessiner_collines(painter, rect, theme)

        painter.restore()
