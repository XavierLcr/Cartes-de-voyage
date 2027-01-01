################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_1_Icones                                      #
# 4.3.1.34 – Badge de la saison (petit calendrier)                             #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import math
from collections.abc import Callable
from datetime import date

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QImage, QLinearGradient, QPainter, QPainterPath

from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_01_soleil_souriant import (
    _dessiner_icone_soleil,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_02_flocon_neige import (
    _dessiner_icone_flocon,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_03_feuille_automne import (
    _dessiner_icone_feuille,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_04_jeune_pousse import (
    _dessiner_icone_pousse,
)


# 1 -- Saison d'une date -------------------------------------------------------


# Premier jour de chaque saison (mois, jour), du plus tardif au plus précoce
DEBUTS_SAISONS = (
    ((12, 21), "hiver"),
    ((9, 22), "automne"),
    ((6, 21), "ete"),
    ((3, 20), "printemps"),
)


def saison_du_jour(jour: date | None = None) -> str:
    """Donne la saison d'une date, celle d'aujourd'hui par défaut."""

    jour = jour or date.today()
    for debut, saison in DEBUTS_SAISONS:
        if (jour.month, jour.day) >= debut:
            return saison
    return "hiver"


# 2 -- Badge -------------------------------------------------------------------


class BadgeSaison:
    """
    Petit calendrier à la couleur d'une saison, avec son icône : un flocon, une
    pousse, un soleil ou une feuille.

    Il se dessine comme les autres icônes, et convient donc à ``creer_icone`` :

        BadgeSaison("ete")(painter, centre, taille)
        BadgeSaison()(painter, centre, taille)  # saison d'aujourd'hui
    """

    # Couleurs du dégradé, du coin en haut à gauche à celui en bas à droite
    COULEURS = {
        "hiver": ("#6DBAF1", "#6D8EF3"),
        "printemps": ("#6DF1AF", "#78F36D"),
        "ete": ("#F1D06D", "#F3A56D"),
        "automne": ("#F1996D", "#F36D78"),
    }

    ICONES = {
        "hiver": _dessiner_icone_flocon,
        "printemps": _dessiner_icone_pousse,
        "ete": _dessiner_icone_soleil,
        "automne": _dessiner_icone_feuille,
    }

    def __init__(self, saison: str | None = None) -> None:
        """saison : clé de ``COULEURS``, ou None pour la saison du jour."""

        self.saison = saison or saison_du_jour()

    def __call__(
        self,
        painter: QPainter,
        centre: QPointF,
        taille: float,
        eclairer: Callable = QColor,
    ) -> None:
        """
        Dessine le badge.

        eclairer : fonction qui adapte une couleur à la lumière du moment.
        """

        rect = QRectF(0, 0, taille, taille)
        rect.moveCenter(centre)
        gauche, haut = rect.left(), rect.top()

        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setPen(Qt.PenStyle.NoPen)

        # -- Corps et vernis -----------------------------------------------------
        corps = QPainterPath()
        corps.addRoundedRect(rect, taille * 0.30, taille * 0.30)
        debut, fin = self.COULEURS[self.saison]
        fond = QLinearGradient(rect.topLeft(), rect.bottomRight())
        fond.setColorAt(0.0, eclairer(debut))
        fond.setColorAt(1.0, eclairer(fin))
        painter.fillPath(corps, fond)

        vernis = QLinearGradient(0, haut, 0, rect.bottom())
        for position, alpha in ((0.0, 70), (0.5, 15), (1.0, 0)):
            vernis.setColorAt(position, QColor(255, 255, 255, alpha))
        painter.fillPath(corps, vernis)

        painter.setClipPath(corps, Qt.ClipOperation.IntersectClip)

        # -- Anneaux de reliure et bandeau ---------------------------------------
        painter.setBrush(QColor(255, 255, 255, 235))
        largeur, hauteur = taille * 0.07, taille * 0.16
        for x in (0.28, 0.72):
            painter.drawRoundedRect(
                QRectF(
                    gauche + taille * x - largeur / 2,
                    haut - hauteur * 0.35,
                    largeur,
                    hauteur,
                ),
                largeur / 2,
                largeur / 2,
            )
        painter.setBrush(QColor(255, 255, 255, 60))
        painter.drawRect(QRectF(gauche, haut + taille * 0.18, taille, taille * 0.16))

        # -- Colline -------------------------------------------------------------
        y = haut + taille * 0.34
        colline = QPainterPath(rect.bottomLeft())
        colline.quadTo(
            QPointF(centre.x(), y + taille * 0.66 * 0.32), rect.bottomRight()
        )
        colline.closeSubpath()
        painter.setBrush(QColor(255, 255, 255, 80))
        painter.drawPath(colline)

        # -- Icône ---------------------------------------------------------------
        self._dessiner_icone(
            painter, QPointF(centre.x(), y + taille * 0.66 * 0.24), taille * 0.66 * 0.9
        )
        painter.restore()

    def _dessiner_icone(self, painter: QPainter, centre: QPointF, taille: float):
        """
        Pose l'icône, dessinée à part : les nervures de la feuille sont
        évidées, et troueraient sinon tout ce qui est déjà dessiné dessous.
        """

        ratio = painter.device().devicePixelRatioF() * abs(painter.transform().m11())
        cote = 2.4 * taille
        image = QImage(
            math.ceil(cote * ratio),
            math.ceil(cote * ratio),
            QImage.Format.Format_ARGB32_Premultiplied,
        )
        image.setDevicePixelRatio(ratio)
        image.fill(Qt.GlobalColor.transparent)

        crayon = QPainter(image)
        crayon.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        self.ICONES[self.saison](crayon, QPointF(cote / 2, cote / 2), taille)
        crayon.end()

        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        painter.drawImage(centre - QPointF(cote / 2, cote / 2), image)
