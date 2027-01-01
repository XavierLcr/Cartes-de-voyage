################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_6/onglet_4_6_2                   #
# Onglet 4.6.2.7 – Pancarte de bois flotté, usée par la mer                    #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import math
import random

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QColor,
    QFont,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QRadialGradient,
)

from _0_Utilitaires._0_02_couleurs import avec_alpha, melanger
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_2.onglet_4_6_2_2_lumiere import (
    Lumiere,
)
from _4_Interface._4_3_Dessins._4_3_0_outils import courbe, crayon, ruban
from _4_Interface._4_3_Dessins._4_3_4_Transports._4_3_4_7_voilier import _forme_texte


# 1 -- Texte sur une ou deux planches ------------------------------------------


def repartir_en_lignes(texte: str, police: str, graisse: QFont.Weight) -> list[str]:
    """Coupe un texte en deux lignes de longueurs proches, s'il a plusieurs mots."""

    mots = texte.split()
    if len(mots) < 2:
        return [texte]

    def longueur(ligne: str) -> float:
        return _forme_texte(ligne, police, graisse)[1].width()

    coupes = [[" ".join(mots[:i]), " ".join(mots[i:])] for i in range(1, len(mots))]
    return min(coupes, key=lambda lignes: max(longueur(ligne) for ligne in lignes))


# 2 -- Pancarte ----------------------------------------------------------------


class Pancarte:
    """
    Pancarte plantée dans l'eau, à l'entrée du port, qui dit ce que l'on compte.

    La mer l'a usée : bois blanchi et fendu, planches un peu de travers, clous
    qui rouillent, algues et coquillages au pied. Le texte, lui, reste net. Son
    encre rappelle celle du total, sur la voile.

    Toutes les tailles sont en parts de ``cote``, la taille de référence du port.
    """

    # Place du milieu de la pancarte, en parts de la carte
    X, Y = 0.168, 0.600

    # Hauteurs au-dessus de l'eau : poteaux, puis haut et bas des planches
    POTEAUX = 0.276
    PLANCHES = (0.254, 0.078)

    # Image de la pancarte : hauteur au-dessus et au-dessous de l'eau
    HAUT, BAS = 0.350, 0.050

    BOIS = ("#80705C", "#B5A68E", "#DCD1BC")
    ENCRE = "#18335A"
    POLICE = "Palatino Linotype"

    # 2.1 -- Géométrie ---------------------------------------------------------

    @staticmethod
    def largeur(rect: QRectF, cote: float) -> float:
        """Largeur des planches."""

        return min(rect.width() * 0.250, cote * 0.46)

    def pied(self, rect: QRectF) -> QPointF:
        """Point où la pancarte est plantée."""
        return QPointF(
            rect.left() + rect.width() * self.X, rect.top() + rect.height() * self.Y
        )

    def cadre(self, rect: QRectF, cote: float) -> QRectF:
        """Place de l'image de la pancarte dans la carte."""

        demi = self.largeur(rect, cote) / 2 + cote * 0.045
        pied = self.pied(rect)
        return QRectF(
            pied.x() - demi,
            pied.y() - cote * self.HAUT,
            2 * demi,
            cote * (self.HAUT + self.BAS),
        )

    def _lanterne(self, largeur: float, cote: float) -> QPointF:
        """Milieu de la lanterne, par rapport au pied."""

        return QPointF(largeur * 0.425, -cote * (self.POTEAUX + 0.030))

    # 2.2 -- Dessin ------------------------------------------------------------

    def dessiner(
        self,
        painter: QPainter,
        pied: QPointF,
        largeur: float,
        cote: float,
        texte: str,
        eclairer: Lumiere,
    ) -> None:
        """Dessine la pancarte. pied : son milieu, au ras de l'eau."""

        hasard = random.Random(4)
        painter.save()
        painter.translate(pied)
        for x, penche in ((-0.425, -1.2), (0.425, 0.8)):
            self._poteau(painter, x * largeur, penche, cote, eclairer, hasard)
        self._corde(painter, QPointF(-0.425 * largeur, 0), cote, eclairer)
        self._dessiner_lanterne(painter, self._lanterne(largeur, cote), cote, eclairer)

        lignes = repartir_en_lignes(texte, self.POLICE, QFont.Weight.Bold)
        haut, bas = (-cote * h for h in self.PLANCHES)
        hauteur = (bas - haut) / len(lignes)
        echelle = self._echelle(lignes, largeur * 0.72, hauteur * 0.67)
        for i, ligne in enumerate(lignes):
            painter.save()
            painter.translate(cote * (-0.004, 0.005)[i % 2], haut + hauteur * (i + 0.5))
            painter.rotate((-0.9, 0.7)[i % 2])
            self._planche(painter, largeur, hauteur * 0.95, cote, eclairer, hasard, i)
            self._ecrire(painter, ligne, echelle, cote, eclairer)
            self._user(painter, largeur, hauteur, cote, eclairer, hasard)
            painter.restore()
        self._algues(painter, QPointF(-0.30 * largeur, bas), cote, eclairer)
        painter.restore()

    def dessiner_lueur(
        self,
        painter: QPainter,
        rect: QRectF,
        cote: float,
        nuit: float,
        temps: float,
    ) -> None:
        """Allume la lanterne, la nuit : sa lueur vacille à peine."""

        if nuit <= 0.02:
            return
        force = nuit * (0.90 + 0.10 * math.sin(temps * 1.3 + 0.8))
        centre = self.pied(rect) + self._lanterne(self.largeur(rect, cote), cote)
        painter.setPen(Qt.PenStyle.NoPen)
        for rayon, alpha in ((0.200, 80), (0.055, 190)):
            halo = QRadialGradient(centre, cote * rayon)
            halo.setColorAt(0.0, avec_alpha("#FFDE9A", round(alpha * force)))
            halo.setColorAt(1.0, avec_alpha("#FFC868", 0))
            painter.setBrush(halo)
            painter.drawEllipse(centre, cote * rayon, cote * rayon)

    # 2.3 -- Poteaux -----------------------------------------------------------

    def _poteau(
        self,
        painter: QPainter,
        x: float,
        penche: float,
        cote: float,
        eclairer: Lumiere,
        hasard: random.Random,
    ) -> None:
        """Pieu rongé par le sel, vert et couvert de coquillages au ras de l'eau."""

        sombre, moyen, clair = ("#5F5142", "#8D7C67", "#B9AA93")
        demi, haut, bas = cote * 0.0125, -cote * self.POTEAUX, cote * self.BAS
        painter.save()
        painter.translate(x, 0)
        painter.rotate(penche)

        # La mer use surtout le bois qu'elle atteint : le pieu y est plus fin
        contour = courbe(
            [
                (-demi * 0.92, haut + cote * 0.004),
                (-demi, haut * 0.5),
                (-demi * 0.76, -cote * 0.022),
                (-demi * 1.02, bas),
                (demi * 1.02, bas),
                (demi * 0.80, -cote * 0.026),
                (demi, haut * 0.5),
                (demi * 0.92, haut + cote * 0.002),
                (demi * 0.1, haut - cote * 0.004),
            ],
            fermee=True,
        )
        volume = QLinearGradient(-demi, 0, demi, 0)
        for t, couleur in ((0.0, moyen), (0.28, clair), (0.65, moyen), (1.0, sombre)):
            volume.setColorAt(t, eclairer(couleur))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.fillPath(contour, volume)

        painter.setClipPath(contour, Qt.ClipOperation.IntersectClip)
        painter.setPen(crayon(avec_alpha(eclairer("#4A3D30"), 120), cote * 0.0016))
        for _ in range(9):
            trait = hasard.uniform(-0.8, 0.8) * demi
            depart = hasard.uniform(0.15, 0.95) * haut
            painter.drawLine(
                QPointF(trait, depart),
                QPointF(trait, depart + cote * hasard.uniform(0.015, 0.045)),
            )
        # Bois mouillé, puis mousse
        mouille = QLinearGradient(0, -cote * 0.075, 0, 0)
        mouille.setColorAt(0.0, avec_alpha(eclairer("#2E3B2C"), 0))
        mouille.setColorAt(0.45, avec_alpha(eclairer("#3C5236"), 170))
        mouille.setColorAt(1.0, avec_alpha(eclairer("#22382F"), 230))
        painter.fillRect(
            QRectF(-2 * demi, -cote * 0.075, 4 * demi, cote * 0.075 + bas), mouille
        )
        painter.restore()

        # Moules et balanes, serrées au ras de l'eau
        painter.save()
        painter.translate(x, 0)
        painter.setPen(Qt.PenStyle.NoPen)
        for k in range(9):
            place = QPointF(
                hasard.uniform(-1.05, 1.05) * demi, -cote * hasard.uniform(0.004, 0.036)
            )
            moule = k % 3 == 0
            rayon = cote * hasard.uniform(0.0034, 0.0048)
            painter.setBrush(eclairer("#27364E" if moule else "#8F9488"))
            painter.drawEllipse(place, rayon * (0.8 if moule else 1.1), rayon * 1.1)
            painter.setBrush(eclairer("#5C7294" if moule else "#E6E4D8"))
            painter.drawEllipse(
                place - QPointF(rayon * 0.2, rayon * 0.25), rayon * 0.5, rayon * 0.6
            )
        painter.restore()

    @staticmethod
    def _corde(
        painter: QPainter, pied: QPointF, cote: float, eclairer: Lumiere
    ) -> None:
        """Vieux cordage enroulé en haut du poteau, dont un bout pend."""

        haut = -cote * 0.272
        painter.setBrush(Qt.BrushStyle.NoBrush)
        pendant = courbe(
            [
                (pied.x() - cote * 0.013, haut + cote * 0.012),
                (pied.x() - cote * 0.024, haut + cote * 0.045),
                (pied.x() - cote * 0.018, haut + cote * 0.085),
                (pied.x() - cote * 0.025, haut + cote * 0.110),
            ]
        )
        for couleur, epaisseur in (("#7E6A4C", 0.0062), ("#CDB98F", 0.0032)):
            painter.setPen(crayon(eclairer(couleur), cote * epaisseur))
            painter.drawPath(pendant)
            for i in range(3):
                y = haut + cote * 0.0072 * i
                painter.drawLine(
                    QPointF(pied.x() - cote * 0.0145, y + cote * 0.002),
                    QPointF(pied.x() + cote * 0.0145, y),
                )

    @staticmethod
    def _dessiner_lanterne(
        painter: QPainter, centre: QPointF, cote: float, eclairer: Lumiere
    ) -> None:
        """Lanterne de marine, posée sur le poteau."""

        c = cote
        painter.save()
        painter.translate(centre)
        painter.setPen(crayon(eclairer("#3E4954"), c * 0.0036))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawArc(
            QRectF(-c * 0.013, -c * 0.036, c * 0.026, c * 0.030), 0, 180 * 16
        )
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(eclairer("#F6E3B0"))
        painter.drawRoundedRect(
            QRectF(-c * 0.0115, -c * 0.016, c * 0.023, c * 0.034), c * 0.008, c * 0.008
        )
        painter.setBrush(eclairer("#4A5662"))
        for y, demi, h in ((-0.022, 0.0125, 0.009), (0.015, 0.0145, 0.013)):
            painter.drawRoundedRect(
                QRectF(-c * demi, c * y, 2 * c * demi, c * h), c * 0.003, c * 0.003
            )
        painter.setPen(crayon(eclairer("#4A5662"), c * 0.0024))
        for x in (-0.0095, 0.0095):
            painter.drawLine(QPointF(c * x, -c * 0.015), QPointF(c * x, c * 0.016))
        painter.restore()

    # 2.4 -- Planches ----------------------------------------------------------

    def _planche(
        self,
        painter: QPainter,
        largeur: float,
        hauteur: float,
        cote: float,
        eclairer: Lumiere,
        hasard: random.Random,
        rang: int,
    ) -> None:
        """Planche blanchie par le soleil, aux bouts rongés et fendus."""

        sombre, moyen, clair = self.BOIS
        demi, h = largeur / 2, hauteur / 2

        def bout(sens: int) -> list[tuple]:
            """Bord rongé, de haut en bas."""

            return [
                (sens * (demi - cote * hasard.uniform(0.000, 0.011)), h * y)
                for y in (-0.93, -0.55, -0.20, 0.12, 0.50, 0.92)
            ]

        def fil(sens: int) -> list[tuple]:
            """Bord long, à peine irrégulier, de gauche à droite."""

            return [
                (demi * x, sens * (h - cote * hasard.uniform(0.0, 0.0032)))
                for x in (-0.94, -0.62, -0.25, 0.10, 0.48, 0.94)
            ]

        points = fil(-1) + bout(1) + fil(1)[::-1] + bout(-1)[::-1]
        contour = QPainterPath(QPointF(*points[0]))
        for point in points[1:]:
            contour.lineTo(*point)
        contour.closeSubpath()

        painter.setPen(Qt.PenStyle.NoPen)
        painter.fillPath(
            contour.translated(cote * 0.004, cote * 0.007), QColor(6, 20, 40, 70)
        )
        painter.fillPath(contour.translated(0, cote * 0.0032), eclairer.toile(sombre))
        teinte = melanger(moyen, clair, (0.55, 0.36)[rang % 2])
        bois = QLinearGradient(0, -h, 0, h)
        bois.setColorAt(0.0, eclairer.toile(melanger(teinte, "#FFFFFF", 0.32)))
        bois.setColorAt(0.22, eclairer.toile(teinte))
        bois.setColorAt(1.0, eclairer.toile(melanger(teinte, sombre, 0.30)))
        painter.fillPath(contour, bois)

        painter.save()
        painter.setClipPath(contour, Qt.ClipOperation.IntersectClip)

        # Veines creusées par le sel, une claire sous chaque sombre
        for k in range(6):
            y = h * (-0.86 + 1.72 * (k + hasard.uniform(0.25, 0.75)) / 6)
            veine = courbe(
                [
                    (
                        -demi + largeur * j / 9,
                        y + cote * 0.0026 * math.sin(j * 0.9 + 2.1 * k + rang),
                    )
                    for j in range(10)
                ]
            )
            for decalage, couleur, alpha in (
                (0.0022, "#F6EEDD", 95),
                (0.0, sombre, 115 if k % 2 else 75),
            ):
                painter.setBrush(Qt.BrushStyle.NoBrush)
                painter.setPen(
                    crayon(avec_alpha(eclairer.toile(couleur), alpha), cote * 0.0019)
                )
                painter.drawPath(veine.translated(0, cote * decalage))
        painter.setPen(Qt.PenStyle.NoPen)

        # Fentes, qui partent des bouts
        for sens, y, longueur in (
            ((1, -0.30, 0.15), (-1, 0.42, 0.09))
            if rang % 2 == 0
            else ((-1, -0.18, 0.13), (1, 0.36, 0.10))
        ):
            fente = QPainterPath(QPointF(sens * demi, h * y - cote * 0.0036))
            fente.quadTo(
                QPointF(sens * demi * (1 - longueur), h * y),
                QPointF(sens * demi * (1 - 2 * longueur), h * y + cote * 0.003),
            )
            fente.quadTo(
                QPointF(sens * demi * (1 - longueur), h * y + cote * 0.003),
                QPointF(sens * demi, h * y + cote * 0.0036),
            )
            painter.fillPath(fente, avec_alpha(eclairer("#3B3024"), 215))

        # Clous, et la rouille qui en a coulé
        for sens in (-1, 1):
            x, y = sens * largeur * 0.425, -h * 0.10
            coulure = QLinearGradient(0, y, 0, h)
            coulure.setColorAt(0.0, avec_alpha(eclairer.toile("#A2532A"), 165))
            coulure.setColorAt(1.0, avec_alpha(eclairer.toile("#A2532A"), 0))
            trace = QPainterPath(QPointF(x - cote * 0.0042, y))
            trace.lineTo(x + cote * 0.0042, y)
            trace.lineTo(x + cote * 0.0016, h)
            trace.lineTo(x - cote * 0.0024, h)
            trace.closeSubpath()
            painter.fillPath(trace, coulure)
            for rayon, couleur in ((0.0052, "#6E3A22"), (0.0024, "#C98A5E")):
                painter.setBrush(eclairer(couleur))
                painter.drawEllipse(QPointF(x, y), cote * rayon, cote * rayon)
        painter.restore()

    @staticmethod
    def _algues(
        painter: QPainter, haut: QPointF, cote: float, eclairer: Lumiere
    ) -> None:
        """Algues laissées par la marée, accrochées sous la planche."""

        painter.setPen(Qt.PenStyle.NoPen)
        for dx, longueur, courbure, couleur in (
            (0.004, 0.040, -0.008, "#2F5535"),
            (0.030, 0.034, 0.010, "#2F5535"),
            (0.012, 0.054, 0.004, "#4A7A40"),
            (0.022, 0.044, -0.005, "#3B663A"),
            (0.017, 0.030, 0.009, "#7BA353"),
        ):
            x, y = haut.x() + cote * dx, haut.y() - cote * 0.008
            painter.fillPath(
                ruban(
                    [
                        (x, y),
                        (x + cote * courbure, y + cote * longueur * 0.55),
                        (x + cote * courbure * 0.3, y + cote * longueur),
                    ],
                    [cote * 0.0085, cote * 0.0105, cote * 0.0020],
                ),
                eclairer(couleur),
            )

    # 2.5 -- Texte -------------------------------------------------------------

    def _echelle(self, lignes: list[str], largeur: float, hauteur: float) -> float:
        """Agrandissement commun à toutes les lignes, pour un même corps."""

        cadres = [
            _forme_texte(ligne, self.POLICE, QFont.Weight.Bold)[1] for ligne in lignes
        ]
        return min(
            largeur / max(1.0, *(cadre.width() for cadre in cadres)),
            hauteur / max(1.0, *(cadre.height() for cadre in cadres)),
        )

    def _ecrire(
        self,
        painter: QPainter,
        ligne: str,
        echelle: float,
        cote: float,
        eclairer: Lumiere,
    ) -> None:
        """Écrit une ligne, centrée sur sa planche et gravée dans le bois."""

        forme, cadre = _forme_texte(ligne, self.POLICE, QFont.Weight.Bold)
        clair = avec_alpha(eclairer.toile("#FFF8E8"), 190)
        for decalage, couleur in ((0.0026, clair), (0.0, QColor(self.ENCRE))):
            painter.save()
            painter.translate(0, cote * decalage)
            painter.scale(echelle, echelle)
            painter.translate(-cadre.center())
            painter.fillPath(forme, couleur)
            painter.restore()

    def _user(
        self,
        painter: QPainter,
        largeur: float,
        hauteur: float,
        cote: float,
        eclairer: Lumiere,
        hasard: random.Random,
    ) -> None:
        """Fines éraflures sur l'encre, assez rares pour ne rien cacher."""

        painter.setPen(
            crayon(avec_alpha(eclairer.toile(self.BOIS[2]), 150), cote * 0.0013)
        )
        for _ in range(11):
            x = largeur * hasard.uniform(-0.38, 0.34)
            y = hauteur * hasard.uniform(-0.30, 0.30)
            painter.drawLine(
                QPointF(x, y),
                QPointF(
                    x + cote * hasard.uniform(0.010, 0.030),
                    y + cote * hasard.uniform(-0.0012, 0.0012),
                ),
            )
