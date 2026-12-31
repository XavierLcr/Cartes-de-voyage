################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_6/onglet_4_6_4                   #
# Onglet 4.6.4.8 – Rideaux fleuris, retenus par une embrasse                   #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import math
import random

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QPainter, QPainterPath

from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_4.onglet_4_6_4_2_scene import (
    LumiereDuSalon,
    Places,
)
from _4_Interface._4_3_Dessins._4_3_2_Mer._4_3_2_00_outils import (
    courbe,
    crayon,
    degrade_haut_bas,
    melanger,
    ruban,
    translucide,
)


# 1 -- Un rideau ---------------------------------------------------------------


class Rideau:
    """
    Rideau de coton fleuri, froncé sur sa tringle et retenu par une embrasse.

    sens : 1 pour celui de gauche, -1 pour celui de droite ; largeur : place qu'il
    prend devant la fenêtre, une fois tiré.
    """

    # Hauteurs, en parts de la carte : tringle, embrasse
    TRINGLE, EMBRASSE = 0.045, 0.44

    def __init__(
        self,
        places: Places,
        lumiere: LumiereDuSalon,
        sens: int,
        largeur: float,
        graine: int,
    ) -> None:
        rect = places.rect
        self.u = places.unite
        self.lumiere = lumiere
        self.sens = sens
        self.largeur = largeur * self.u
        self.bord = rect.left() if sens > 0 else rect.right()
        self.haut = rect.top() + self.TRINGLE * rect.height()
        self.taille = rect.top() + self.EMBRASSE * rect.height()
        self.bas = places.rebord + 6 * self.u
        self.graine = graine

        # Chaque pli a sa place et son ondulation
        hasard = random.Random(graine)
        n = 7
        self.plis = [(i + hasard.uniform(0.25, 0.75)) / n for i in range(n)]
        self.phases = [hasard.uniform(0, math.tau) for _ in range(4)]

    def _etendue(self, y: float) -> float:
        """Largeur du tissu à cette hauteur : froncé en haut, serré à l'embrasse."""

        if y <= self.taille:
            t = (y - self.haut) / (self.taille - self.haut)
            # Le tissu bouffe un peu avant d'être serré
            plein = 1.32 - 0.16 * t + 0.10 * math.sin(math.pi * t)
            serre = max(0.0, (t - 0.48) / 0.52)
            return self.largeur * (plein - 0.66 * serre * serre * (3 - 2 * serre))
        t = min(1.0, (y - self.taille) / (self.bas - self.taille))
        return self.largeur * (0.50 + 0.46 * (1 - (1 - t) ** 2.2))

    def point(self, part: float, y: float) -> QPointF:
        """Point du tissu ; part : 0 contre le mur, 1 au bord libre."""

        u, (a, b, c, _) = self.u, self.phases
        onde = 1.5 * math.sin(y / (31 * u) + a + 5 * part)
        onde += 0.8 * math.sin(y / (13 * u) + b + 9 * part)
        onde *= u * (0.25 + 0.75 * part)
        # Tiré vers le mur, le tissu tombe plus bas du côté libre
        affaisse = 7 * u * part * math.exp(-(((y - self.taille) / (40 * u)) ** 2))
        return QPointF(
            self.bord + self.sens * (part * self._etendue(y) + onde),
            y + affaisse + 0.6 * u * math.sin(c + 7 * part),
        )

    def _ligne(self, part: float, pas: int = 22) -> list[tuple]:
        """Points d'une ligne qui descend dans le tissu."""

        points = []
        for i in range(pas + 1):
            place = self.point(part, self.haut + (self.bas - self.haut) * i / pas)
            points.append((place.x(), place.y()))
        return points

    def _tissu(self) -> QPainterPath:
        """Contour du rideau, dont l'ourlet suit les plis."""

        u, dehors = self.u, self.bord - self.sens * 6 * self.u
        contour = courbe(self._ligne(1.0))
        ourlet = []
        for i in range(17):
            part = 1 - i / 16
            place = self.point(part, self.bas)
            creux = math.sin(part * len(self.plis) * math.tau + self.phases[3])
            ourlet.append((place.x(), place.y() + 1.9 * u * creux))
        contour.connectPath(courbe(ourlet))
        contour.lineTo(dehors, self.bas)
        contour.lineTo(dehors, self.haut)
        contour.closeSubpath()
        return contour

    # 1.1 -- Dessin ------------------------------------------------------------

    def dessiner(self, painter: QPainter) -> None:
        """Dessine le tissu, ses fleurs, ses plis, son volant et l'embrasse."""

        u, sens, nuit = self.u, self.sens, self.lumiere.nuit
        clair, sombre = self.lumiere["rideau"], self.lumiere["rideau_ombre"]
        tissu = self._tissu()

        # Ombre portée sur la fenêtre
        for decalage, alpha in ((1.5, 34), (3.5, 22), (6, 12)):
            painter.fillPath(
                tissu.translated(sens * decalage * u, 0.6 * decalage * u),
                translucide("#1A2350", alpha),
            )
        self._volant(painter)
        painter.fillPath(
            tissu,
            degrade_haut_bas(
                self.haut,
                self.bas,
                (0, melanger(clair, sombre, 0.34)),
                (0.10, clair),
                (0.36, clair),
                (0.46, melanger(clair, sombre, 0.30)),
                (0.60, clair),
                (1, melanger(clair, sombre, 0.12)),
            ),
        )

        painter.save()
        painter.setClipPath(tissu, Qt.ClipOperation.IntersectClip)
        self._fleurs(painter)

        # Plis : un creux sombre, puis le dos du pli qui prend la lumière
        painter.setPen(Qt.PenStyle.NoPen)
        lueur = 105 - 74 * nuit
        hasard = random.Random(self.graine + 1)
        for part in self.plis:
            ligne = self._ligne(part)
            force = hasard.uniform(0.75, 1.15)
            serre = [
                self._etendue(self.haut + (self.bas - self.haut) * i / 22)
                / self.largeur
                for i in range(23)
            ]
            for epaisseur, alpha in ((7.5, 30), (4.4, 42), (1.8, 62)):
                largeurs = [epaisseur * u * s * force for s in serre]
                painter.fillPath(
                    ruban(ligne, largeurs), translucide(sombre, round(alpha * force))
                )
            clairs = [
                (x + sens * 3.6 * u * s, y)
                for (x, y), s in zip(ligne, serre, strict=True)
            ]
            for epaisseur, part_lueur in ((3.4, 0.35), (1.5, 0.75)):
                largeurs = [epaisseur * u * s for s in serre]
                painter.fillPath(
                    ruban(clairs, largeurs),
                    translucide("#FFFFFF", round(lueur * part_lueur)),
                )
        painter.restore()

        self._embrasse(painter)

    def _volant(self, painter: QPainter) -> None:
        """Petit volant de dentelle, cousu au bord libre."""

        u, y, i = self.u, self.haut + 2 * self.u, 0
        blanc = self.lumiere("#FBFAFF", 0.55)
        creux = self.lumiere("#B5B0DE", 0.55)
        painter.setPen(crayon(translucide(creux, 170), 0.5 * u))
        while y < self.bas - u:
            # Les festons se resserrent près de l'embrasse
            place = self.point(1.0, y)
            serre = 0.72 + 0.28 * min(1.0, abs(y - self.taille) / (45 * u))
            painter.setBrush(blanc if i % 2 else melanger(blanc, creux, 0.22))
            painter.drawEllipse(place, 3.6 * u * serre, 3.0 * u)
            y += 3.9 * u
            i += 1
        painter.setPen(Qt.PenStyle.NoPen)

    def _fleurs(self, painter: QPainter) -> None:
        """Petits bouquets imprimés sur le coton."""

        u, hasard = self.u, random.Random(self.graine + 2)
        feuille = self.lumiere("#7FA58E", 0.55)
        roses = [
            [self.lumiere(teinte, 0.55) for teinte in teintes]
            for teintes in (
                ("#F6D3E4", "#E79FC2", "#C46C9C"),
                ("#FFFFFF", "#E6E1FA", "#B9A9E4"),
                ("#E3DBFF", "#8F7BD0", "#6C57B0"),
            )
        ]
        painter.setPen(Qt.PenStyle.NoPen)
        y, rang = self.haut + 7 * u, 0
        while y < self.bas:
            for colonne in range(4):
                part = (colonne + 0.25 + 0.5 * (rang % 2)) / 4
                centre = self.point(
                    part + hasard.uniform(-0.04, 0.04), y + hasard.uniform(-2, 2) * u
                )
                # Le tissu froncé montre des fleurs plus étroites
                serre = min(1.0, 0.35 + 0.6 * self._etendue(y) / self.largeur)
                taille = hasard.uniform(0.75, 1.1)
                painter.save()
                painter.translate(centre)
                painter.scale(serre * u * taille, u * taille)
                painter.rotate(hasard.uniform(-35, 35))
                painter.setBrush(feuille)
                for angle in (25, 155, 265):
                    painter.save()
                    painter.rotate(angle)
                    painter.drawEllipse(QPointF(4.1, 0), 2.3, 1.05)
                    painter.restore()
                petale, creux, coeur = roses[(rang + colonne) % 3]
                for i in range(5):
                    angle = math.tau * i / 5
                    painter.setBrush(petale if i % 2 else melanger(petale, creux, 0.4))
                    painter.drawEllipse(
                        QPointF(1.7 * math.cos(angle), 1.7 * math.sin(angle)), 1.5, 1.5
                    )
                painter.setBrush(creux)
                painter.drawEllipse(QPointF(0, 0), 1.35, 1.35)
                painter.setBrush(coeur)
                painter.drawEllipse(QPointF(0.2, 0.2), 0.6, 0.6)
                painter.restore()
            y += 13 * u
            rang += 1

    def _embrasse(self, painter: QPainter) -> None:
        """Bande de tissu qui retient le rideau, nouée du côté du mur."""

        u, sens = self.u, self.sens
        clair = melanger(self.lumiere["rideau_ombre"], self.lumiere["rideau"], 0.30)
        sombre = self.lumiere["rideau_ombre"]
        libre = self.point(1.0, self.taille)
        points = [
            (self.bord - sens * 5 * u, self.taille - 6 * u),
            (self.bord + sens * 0.45 * self._etendue(self.taille), self.taille + 3 * u),
            (libre.x() + sens * 1.5 * u, libre.y() - 1.5 * u),
        ]
        bande = ruban(points, [6.5 * u, 7.6 * u, 6.0 * u])
        painter.fillPath(bande.translated(0, 1.8 * u), translucide("#1A2350", 70))
        painter.fillPath(bande, clair)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        for dy, couleur, alpha in (
            (-2.4, "#FFFFFF", round(120 - 80 * self.lumiere.nuit)),
            (2.5, sombre, 170),
        ):
            painter.setPen(crayon(translucide(couleur, alpha), 0.9 * u))
            painter.drawPath(courbe([(x, y + dy * u) for x, y in points]))
        painter.setPen(Qt.PenStyle.NoPen)


# 2 -- Paire de rideaux --------------------------------------------------------


def dessiner_rideaux(
    painter: QPainter, places: Places, lumiere: LumiereDuSalon
) -> None:
    """Les deux rideaux, pendus à leurs tringles."""

    rideaux = [
        Rideau(places, lumiere, 1, 34, 3),
        Rideau(places, lumiere, -1, 42, 12),
    ]
    for rideau in rideaux:
        rideau.dessiner(painter)
    _dessiner_tringles(painter, places, lumiere, rideaux)


def _dessiner_tringles(
    painter: QPainter, places: Places, lumiere: LumiereDuSalon, rideaux: list[Rideau]
) -> None:
    """Tringle de laiton et anneaux auxquels les rideaux sont pendus."""

    u, rect = places.unite, places.rect
    y = rideaux[0].haut - 1.5 * u
    laiton = [lumiere(c, 0.45) for c in ("#F7E2A8", "#C99A4B", "#7A5526")]

    for rideau in rideaux:
        bout = rideau.bord + rideau.sens * (1.32 * rideau.largeur + 12 * u)
        gauche, droite = sorted((rideau.bord - rideau.sens * 6 * u, bout))
        barre = QRectF(gauche, y - 1.5 * u, droite - gauche, 3 * u)
        painter.fillRect(barre.translated(0.8 * u, 2.2 * u), translucide("#120B14", 90))
        painter.fillRect(
            barre,
            degrade_haut_bas(
                barre.top(),
                barre.bottom(),
                (0, laiton[1]),
                (0.35, laiton[0]),
                (1, laiton[2]),
            ),
        )
        # Boule au bout de la tringle, et anneaux
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(laiton[2])
        painter.drawEllipse(QPointF(bout, y), 3.2 * u, 3.2 * u)
        painter.setBrush(laiton[1])
        painter.drawEllipse(QPointF(bout - 0.3 * u, y - 0.4 * u), 2.7 * u, 2.7 * u)
        painter.setBrush(laiton[0])
        painter.drawEllipse(QPointF(bout - 0.9 * u, y - 1.1 * u), 1.0 * u, 1.0 * u)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        for part in (0.10, 0.31, 0.52, 0.74, 0.95):
            centre = rideau.point(part, rideau.haut)
            centre.setY(y + 0.8 * u)
            painter.setPen(crayon(laiton[2], 1.6 * u))
            painter.drawEllipse(centre, 2.0 * u, 3.4 * u)
            painter.setPen(crayon(laiton[0], 0.7 * u))
            painter.drawEllipse(centre - QPointF(0.2, 0.2) * u, 2.0 * u, 3.4 * u)
    painter.setPen(Qt.PenStyle.NoPen)
    # La poutre fait de l'ombre à la tringle, tout en haut
    painter.fillRect(
        QRectF(rect.left(), rect.top(), rect.width(), 5 * u),
        degrade_haut_bas(
            rect.top(),
            rect.top() + 5 * u,
            (0, translucide("#120B14", 80)),
            (1, translucide("#120B14", 0)),
        ),
    )
