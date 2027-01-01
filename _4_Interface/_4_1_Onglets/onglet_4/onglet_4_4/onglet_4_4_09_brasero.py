################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_4                                #
# Onglet 4.4.9 – Brasero sur bloc de marbre                                    #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math
import random

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPainterPath, QPen

from _0_Utilitaires._0_02_couleurs import degrade, degrade_horizontal
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_4.onglet_4_4_08_bloc_marbre import (
    BlocMarbre,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_4.onglet_4_4_10_outils import (
    courbe_approchee,
)
from _4_Interface._4_3_Dessins._4_3_0_outils import dessiner_tache


# 1 -- Classe du brasero -------------------------------------------------------


class BraseroMarbre:
    """
    Dessine une vasque de bronze posée sur un piédestal de marbre.

    Le piédestal et la vasque sont fixes (`dessiner`) ; la flamme est animée
    et se dessine à part (`dessiner_flamme`). Le temps avance par `animer`.
    """

    # Langues de feu : (décalage, hauteur, largeur, phase)
    LANGUES = (
        (-0.27, 0.58, 0.34, 1.3),
        (0.28, 0.50, 0.32, 2.8),
        (-0.10, 0.78, 0.40, 4.1),
        (0.05, 1.00, 0.52, 0.0),
    )

    # Couches de couleur : (échelle, couleur du pied, couleur de la pointe)
    COUCHES = (
        (1.00, QColor(255, 128, 24, 225), QColor(206, 44, 10, 95)),
        (0.76, QColor(255, 170, 38, 235), QColor(255, 104, 20, 130)),
        (0.52, QColor(255, 221, 92, 240), QColor(255, 176, 44, 140)),
        (0.30, QColor(255, 252, 226, 245), QColor(255, 232, 140, 150)),
    )

    def __init__(self, graine: int = 42):

        rng = random.Random(graine)

        self._phase = rng.uniform(0, 10)
        self._bloc = BlocMarbre(graine=graine)

        # Paramètres fixes, pour que les étincelles suivent une vraie trajectoire
        self._etincelles = [
            {
                "x": rng.uniform(-0.42, 0.42),
                "depart": rng.random(),
                "vitesse": rng.uniform(0.35, 0.80),
                "taille": rng.uniform(0.55, 1.25),
                "oscillation": rng.uniform(0.7, 1.5),
            }
            for _ in range(9)
        ]

    def animer(self, delta_s: float) -> None:
        """Fait évoluer la flamme."""

        self._phase += delta_s

    # 1.1 -- Géométrie ---------------------------------------------------------

    @staticmethod
    def _geometrie(rect: QRectF) -> dict:
        """Calcule les zones du piédestal, de la vasque et de la flamme."""

        cx = rect.center().x()
        l, h = rect.width(), rect.height()
        y_bloc = rect.bottom() - h * 0.36
        y_bord = y_bloc - h * 0.215

        return {
            "bloc": QRectF(cx - l * 0.32, y_bloc, l * 0.64, h * 0.36),
            # Ouverture de la vasque, vue légèrement de dessus
            "bord": QRectF(cx - l * 0.42, y_bord - h * 0.034, l * 0.84, h * 0.068),
            "y_pied": y_bloc - h * 0.012,
            "flamme": QRectF(cx - l * 0.32, y_bord - h * 0.40, l * 0.64, h * 0.42),
        }

    # 1.2 -- Vasque ------------------------------------------------------------

    @staticmethod
    def _bronze(rect: QRectF):
        """Dégradé d'un bronze poli, éclairé par la gauche."""

        return degrade_horizontal(
            rect,
            (0.0, "#4A3018"),
            (0.22, "#B98545"),
            (0.36, "#F3D296"),
            (0.52, "#A8743A"),
            (0.80, "#553719"),
            (1.0, "#2F1D0F"),
        )

    def _dessiner_corps(self, painter: QPainter, bord: QRectF, y_pied: float) -> None:
        """Dessine le pied, le nœud et la panse de la vasque."""

        cx, y_haut = bord.center().x(), bord.center().y()
        demi = bord.width() / 2
        h = y_pied - y_haut

        painter.setPen(QPen(QColor("#2A1A0E"), 0.7))

        # Pied évasé
        pied = QPainterPath(QPointF(cx - demi * 0.42, y_pied))
        pied.cubicTo(
            QPointF(cx - demi * 0.36, y_pied - h * 0.16),
            QPointF(cx - demi * 0.12, y_pied - h * 0.14),
            QPointF(cx - demi * 0.11, y_pied - h * 0.42),
        )
        pied.lineTo(cx + demi * 0.11, y_pied - h * 0.42)
        pied.cubicTo(
            QPointF(cx + demi * 0.12, y_pied - h * 0.14),
            QPointF(cx + demi * 0.36, y_pied - h * 0.16),
            QPointF(cx + demi * 0.42, y_pied),
        )
        pied.closeSubpath()
        painter.setBrush(self._bronze(pied.boundingRect()))
        painter.drawPath(pied)

        # Panse
        panse = QPainterPath(QPointF(cx - demi, y_haut))
        panse.cubicTo(
            QPointF(cx - demi * 0.90, y_haut + h * 0.46),
            QPointF(cx - demi * 0.40, y_haut + h * 0.66),
            QPointF(cx, y_haut + h * 0.66),
        )
        panse.cubicTo(
            QPointF(cx + demi * 0.40, y_haut + h * 0.66),
            QPointF(cx + demi * 0.90, y_haut + h * 0.46),
            QPointF(cx + demi, y_haut),
        )
        panse.closeSubpath()
        painter.setBrush(self._bronze(bord))
        painter.drawPath(panse)

        # Godrons rayonnant sous la panse
        painter.save()
        painter.setClipPath(panse)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor(42, 26, 14, 110), 0.7))
        for i in range(-3, 4):
            godron = QPainterPath(QPointF(cx + demi * 0.27 * i, y_haut + h * 0.12))
            godron.quadTo(
                QPointF(cx + demi * 0.20 * i, y_haut + h * 0.42),
                QPointF(cx + demi * 0.04 * i, y_haut + h * 0.68),
            )
            painter.drawPath(godron)
        painter.restore()

    def _dessiner_bord(self, painter: QPainter, bord: QRectF, avant: bool) -> None:
        """
        Dessine l'ouverture de la vasque.

        avant : seulement la moitié avant, qui passe devant la flamme.
        """

        epaisseur = bord.height() * 0.30

        painter.save()

        if avant:
            painter.setClipRect(
                bord.adjusted(-2, bord.height() / 2, 2, epaisseur + 2),
                Qt.ClipOperation.IntersectClip,
            )
        else:
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor("#2B150B"))
            painter.drawEllipse(bord)

        painter.setBrush(Qt.BrushStyle.NoBrush)
        for largeur, pinceau in (
            (epaisseur * 1.7, QColor("#2A1A0E")),
            (epaisseur * 1.2, self._bronze(bord)),
        ):
            stylo = QPen()
            stylo.setWidthF(largeur)
            stylo.setBrush(pinceau)
            painter.setPen(stylo)
            painter.drawEllipse(bord)

        painter.restore()

    # 1.3 -- Flamme ------------------------------------------------------------

    def _langue(
        self, base: QPointF, hauteur: float, largeur: float, phase: float
    ) -> QPainterPath:
        """Crée une langue de feu, qui ondule de plus en plus vers la pointe."""

        n = 9
        gauche, droite = [], []

        for i in range(n + 1):
            t = i / n
            demi = largeur / 2 * (1 - t) ** 1.15 * (0.62 + 1.75 * t)
            demi *= 1 + 0.13 * math.sin(phase * 8.0 - t * 9.0)
            derive = (
                largeur
                * t**1.4
                * (
                    0.24 * math.sin(phase * 6.1 - t * 4.2)
                    + 0.12 * math.sin(phase * 10.3 - t * 7.0 + 1.7)
                )
            )
            y = base.y() - hauteur * t
            gauche.append((base.x() + derive - demi, y))
            droite.append((base.x() + derive + demi, y))

        return courbe_approchee(gauche + droite[-2::-1], fermee=True)

    def _dessiner_langues(self, painter: QPainter, rect: QRectF) -> None:
        """Dessine le feu couche par couche, pour que les langues se fondent."""

        painter.setPen(Qt.PenStyle.NoPen)

        for echelle, pied, pointe in self.COUCHES:
            for decalage, part_h, part_l, phase in self.LANGUES:
                souffle = 1 + 0.07 * math.sin(self._phase * 7.3 + phase * 2)
                hauteur = rect.height() * part_h * echelle * souffle
                largeur = rect.width() * part_l * (0.35 + 0.65 * echelle)
                base = QPointF(
                    rect.center().x() + rect.width() * decalage * (0.4 + 0.6 * echelle),
                    rect.bottom(),
                )
                painter.setBrush(
                    degrade(
                        base,
                        base - QPointF(0, hauteur),
                        (0.0, pied),
                        (0.45, pied),
                        (1.0, pointe),
                    )
                )
                painter.drawPath(
                    self._langue(base, hauteur, largeur, self._phase + phase)
                )

    def _dessiner_etincelles(self, painter: QPainter, rect: QRectF) -> None:
        """Dessine quelques braises qui montent et s'éteignent."""

        painter.setPen(Qt.PenStyle.NoPen)

        for i, etincelle in enumerate(self._etincelles):
            t = (etincelle["depart"] + self._phase * etincelle["vitesse"]) % 1.0
            x = (
                rect.center().x()
                + etincelle["x"] * rect.width() * 0.7
                + math.sin(self._phase * 4.0 * etincelle["oscillation"] + i)
                * rect.width()
                * 0.07
            )
            rayon = max(0.6, rect.width() * 0.022) * etincelle["taille"]

            painter.setBrush(
                QColor(255, round(235 - 90 * t), 90, round(230 * (1 - t) ** 1.3))
            )
            painter.drawEllipse(
                QPointF(x, rect.bottom() - rect.height() * (0.35 + t * 0.95)),
                rayon * (1 - 0.45 * t),
                rayon * (1 - 0.45 * t),
            )

    # 1.4 -- Dessin principal --------------------------------------------------

    def dessiner(
        self,
        painter: QPainter,
        rect: QRectF,
        theme,
        fuite: QPointF | None = None,
    ) -> None:
        """Dessine le piédestal et la vasque, sans la flamme."""

        if rect.width() <= 0 or rect.height() <= 0:
            return

        zones = self._geometrie(rect)

        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        # L'ombre du piédestal reste sur la marche qui le porte
        painter.save()
        painter.setClipRect(rect.adjusted(-rect.width(), 0, rect.width(), 1.0))
        self._bloc.dessiner(painter, zones["bloc"], theme, fuite)
        painter.restore()

        self._dessiner_corps(painter, zones["bord"], zones["y_pied"])
        self._dessiner_bord(painter, zones["bord"], avant=False)

        painter.restore()

    def dessiner_flamme(self, painter: QPainter, rect: QRectF, nuit: float) -> None:
        """
        Dessine la flamme et sa lueur.

        nuit : 0 en plein jour, 1 la nuit, quand la lueur éclaire les murs.
        """

        if rect.width() <= 0 or rect.height() <= 0:
            return

        zones = self._geometrie(rect)
        flamme = zones["flamme"]
        pulsation = (
            1
            + 0.05 * math.sin(self._phase * 8.2)
            + 0.03 * math.sin(self._phase * 13.1 + 1)
        )

        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        dessiner_tache(
            painter,
            QPointF(flamme.center().x(), flamme.bottom() - flamme.height() * 0.35),
            rect.width() * (0.85 + 0.75 * nuit) * pulsation,
            rect.width() * (0.85 + 0.65 * nuit) * pulsation,
            QColor(255, 158, 62, round(70 + 75 * nuit)),
        )

        self._dessiner_langues(painter, flamme)
        self._dessiner_etincelles(painter, flamme)

        # Le bord avant de la vasque cache le pied des flammes
        self._dessiner_bord(painter, zones["bord"], avant=True)

        painter.restore()
