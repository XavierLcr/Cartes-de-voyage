################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_6/onglet_4_6_2                   #
# Onglet 4.6.2.3 – Mer du port : houle, reflets et sillage du voilier          #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import math
import random

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QLinearGradient, QPainter, QPainterPath, QPolygonF

from _4_Interface._4_3_Dessins._4_3_2_Mer._4_3_2_00_outils import (
    crayon,
    melanger,
    translucide,
)


# 1 -- Classe de la houle ------------------------------------------------------


class Houle:
    """
    Mer vue d'un peu haut, faite de rangées de vagues, du large vers le quai.

    Ce qui flotte est posé sur une rangée et suit sa vague. ``immerger`` cache
    ensuite le bas de la coque, comme si l'eau passait devant.

    Tout est lent : une vague met une dizaine de secondes à passer.
    """

    # Hauteur de chaque rangée, en parts de la carte depuis le haut
    RANGEES = (0.312, 0.342, 0.382, 0.435, 0.505, 0.585, 0.670, 0.755, 0.840)

    # Rangées qui portent le voilier et la bouée
    RANGEE_VOILIER = 4
    RANGEE_BOUEE = 5

    def __init__(self, horizon: float) -> None:

        self._horizon = horizon
        self._temps = 0.0

        rng = random.Random()
        self._phases = [
            (rng.uniform(0.0, math.tau), rng.uniform(0.0, math.tau))
            for _ in self.RANGEES
        ]

        # Écume du sillage : (écart au milieu, rayon, opacité)
        self._bulles = [
            (rng.uniform(-1.0, 1.0), rng.uniform(0.5, 1.0), rng.uniform(0.55, 1.0))
            for _ in range(97)
        ]

    def avancer(self, delta_s: float) -> None:
        self._temps += delta_s

    # 1.1 -- Géométrie ---------------------------------------------------------

    def surface(self, rect: QRectF, k: int, x: float) -> float:
        """Ordonnée de la rangée k à l'abscisse x."""

        rang = self.RANGEES[k]
        pres = (rang - self._horizon) / (1 - self._horizon)
        t = (x - rect.left()) / max(1.0, rect.width())
        phase, phase_2 = self._phases[k]

        # Les vagues sont plus longues et plus hautes de près que de loin
        ondes = 5.2 - 3.0 * pres
        amplitude = rect.height() * (0.0022 + 0.0115 * pres)
        vague = math.sin(math.tau * t * ondes - self._temps * 0.62 + phase)
        vague += 0.38 * math.sin(
            math.tau * t * ondes * 2.3 - self._temps * 0.85 + phase_2
        )
        # La houle soulève aussi toute la rangée, l'une après l'autre
        vague += 0.55 * math.sin(self._temps * 0.55 - k * 0.8)

        return rect.top() + rect.height() * rang + amplitude * vague

    def pente(self, rect: QRectF, k: int, x: float, longueur: float) -> float:
        """Inclinaison de la vague sous un objet qui flotte, en degrés."""

        demi = longueur / 2
        ecart = self.surface(rect, k, x + demi) - self.surface(rect, k, x - demi)
        return math.degrees(math.atan2(ecart, longueur))

    # 1.2 -- Eau ---------------------------------------------------------------

    def _eau(self, rect: QRectF, palette: dict) -> QLinearGradient:
        """
        Couleur de l'eau, plus profonde que sur la plage voisine : c'est sur
        elle que se détache l'écume.
        """

        horizon = rect.top() + rect.height() * self._horizon
        haut, bas = palette["mer_haut"], palette["mer_bas"]
        eau = QLinearGradient(0, horizon, 0, rect.bottom())
        eau.setColorAt(0.0, melanger(haut, palette["ciel_bas"], 0.35))
        eau.setColorAt(0.10, melanger(haut, bas, 0.30))
        eau.setColorAt(0.42, melanger(haut, bas, 0.62))
        eau.setColorAt(1.0, melanger(bas, "#0B2F55", 0.22))
        return eau

    def dessiner_fond(self, painter: QPainter, rect: QRectF, palette: dict) -> None:
        """Dessine l'eau immobile, sous les vagues."""

        horizon = rect.top() + rect.height() * self._horizon
        painter.fillRect(
            QRectF(rect.left(), horizon, rect.width(), rect.bottom() - horizon),
            self._eau(rect, palette),
        )

    def dessiner_rangees(
        self, painter: QPainter, rect: QRectF, palette: dict, debut: int, fin: int
    ) -> None:
        """Dessine les rangées de vagues, de debut à fin exclue."""

        n = 52
        clair = melanger(palette["mer_haut"], palette["ecume"], 0.35)

        for k in range(debut, fin):
            rang = self.RANGEES[k]
            suivante = self.RANGEES[k + 1] if k + 1 < len(self.RANGEES) else 0.93
            pres = (rang - self._horizon) / (1 - self._horizon)
            creux = rect.height() * (suivante - rang)

            points = [
                QPointF(x, self.surface(rect, k, x))
                for x in (rect.left() + rect.width() * i / n for i in range(n + 1))
            ]
            y = rect.top() + rect.height() * rang

            # Une lumière sous la crête, qui se fond dans la vague suivante
            corps = QPolygonF(points)
            corps.append(QPointF(rect.right(), y + creux))
            corps.append(QPointF(rect.left(), y + creux))
            lumiere = QLinearGradient(0, y - creux * 0.10, 0, y + creux * 0.95)
            lumiere.setColorAt(0.0, translucide(clair, round(58 + 34 * pres)))
            lumiere.setColorAt(0.45, translucide(clair, round(16 + 10 * pres)))
            lumiere.setColorAt(1.0, translucide(clair, 0))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(lumiere)
            painter.drawPolygon(corps)

            # La crête est une bande pleine : un trait coûterait trois fois plus
            # de temps à dessiner
            epaisseur = QPointF(0, rect.height() * (0.0025 + 0.0045 * pres))
            painter.setBrush(translucide(palette["ecume"], round(70 + 60 * pres)))
            painter.drawPolygon(
                QPolygonF(points + [point + epaisseur for point in reversed(points)])
            )

    def immerger(
        self,
        painter: QPainter,
        rect: QRectF,
        palette: dict,
        k: int,
        x_min: float,
        x_max: float,
        profondeur: float,
        ombre: QColor,
        presence: float = 1.0,
    ) -> None:
        """
        Repeint l'eau devant le bas d'un objet posé sur la rangée k.

        ombre : couleur de l'objet, qui s'y reflète.
        presence : force du reflet (0-1), quand l'objet n'est pas tout à fait là.
        """

        n = 16
        crete = [
            QPointF(x, self.surface(rect, k, x))
            for x in (x_min + (x_max - x_min) * i / n for i in range(n + 1))
        ]

        def bande(epaisseur: float, marge: float = 0.0) -> QPainterPath:
            forme = QPainterPath(crete[0] + QPointF(marge, 0))
            for point in crete[1:-1]:
                forme.lineTo(point)
            forme.lineTo(crete[-1] - QPointF(marge, 0))
            for i, point in enumerate(reversed(crete)):
                # Le reflet s'amincit aux deux bouts et ondule avec la vague
                t = i / n
                creux = epaisseur * math.sin(math.pi * t) ** 0.6 if marge else epaisseur
                creux *= 1 + 0.10 * math.sin(self._temps * 0.9 + i * 1.4)
                forme.lineTo(
                    min(max(point.x(), x_min + marge), x_max - marge),
                    point.y() + creux,
                )
            forme.closeSubpath()
            return forme

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(self._eau(rect, palette))
        painter.drawPath(bande(profondeur))
        painter.setBrush(translucide(ombre, round(70 * presence)))
        painter.drawPath(bande(profondeur * 0.9, (x_max - x_min) * 0.06))

    # 1.3 -- Reflets -----------------------------------------------------------

    def dessiner_reflets(
        self,
        painter: QPainter,
        rect: QRectF,
        x: float,
        largeur: float,
        couleur: QColor | str,
        alpha: float,
        fin: float = 0.80,
    ) -> None:
        """Dessine la traînée brisée d'une lumière sur l'eau, à l'aplomb de x."""

        if alpha < 2:
            return

        n = 13
        for i in range(n):
            t = i / (n - 1)
            y = self._horizon + 0.012 + (fin - self._horizon) * t**1.35
            vie = 0.55 + 0.45 * math.sin(self._temps * 0.8 + i * 2.1)
            demi = largeur * (0.35 + 0.65 * t) * (0.45 + 0.55 * vie)
            ecart = largeur * 0.28 * math.sin(self._temps * 0.5 + i * 1.7)
            painter.setPen(
                crayon(
                    translucide(couleur, round(alpha * vie * (1 - 0.75 * t))),
                    rect.height() * (0.004 + 0.006 * t),
                )
            )
            y = rect.top() + rect.height() * y
            painter.drawLine(QPointF(x + ecart - demi, y), QPointF(x + ecart + demi, y))

    # 1.4 -- Sillage -----------------------------------------------------------

    def dessiner_sillage(
        self,
        painter: QPainter,
        rect: QRectF,
        palette: dict,
        x_poupe: float,
        taille: float,
        parcours: float,
    ) -> None:
        """
        Dessine l'écume laissée derrière la poupe, vers la gauche.

        taille : longueur du voilier.
        parcours : distance déjà parcourue. Les bulles restent là où la coque
            les a fait naître, s'écartent doucement, puis se dissipent.
        """

        k, ecume = self.RANGEE_VOILIER, palette["ecume"]
        longueur = taille * 1.15
        bas = taille * 0.030

        # Nappe qui s'ouvre en V
        n = 16
        nappe = QPainterPath()
        for signe in (-1, 1):
            for i in range(n + 1):
                t = i / n if signe < 0 else 1 - i / n
                x = x_poupe + taille * 0.05 - longueur * t
                demi = taille * (0.012 + 0.066 * t**0.8)
                point = QPointF(x, self.surface(rect, k, x) + bas + signe * demi)
                nappe.lineTo(point) if nappe.elementCount() else nappe.moveTo(point)
        nappe.closeSubpath()
        voile = QLinearGradient(x_poupe, 0, x_poupe - longueur, 0)
        for t, alpha in ((0.0, 200), (0.12, 120), (0.45, 48), (1.0, 0)):
            voile.setColorAt(t, translucide(ecume, alpha))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(voile)
        painter.drawPath(nappe)

        # Bulles semées à intervalles réguliers le long de la route
        pas = taille * 0.021
        premiere = math.floor(parcours / pas)
        for numero in range(premiere, premiere - math.ceil(longueur / pas), -1):
            ecart, rayon, force = self._bulles[numero % len(self._bulles)]
            t = (parcours - numero * pas) / longueur
            if not 0 <= t < 1:
                continue
            x = x_poupe - longueur * t
            demi = taille * (0.014 + 0.070 * t**0.8)
            # Elles naissent et disparaissent en douceur
            alpha = 235 * force * min(1.0, t * 14) * (1 - t) ** 1.3
            r = taille * 0.0125 * rayon * (1.1 - 0.5 * t)
            painter.setBrush(translucide(ecume, round(alpha)))
            painter.drawEllipse(
                QPointF(x, self.surface(rect, k, x) + bas + ecart * demi), r, r * 0.75
            )

    def dessiner_moustache(
        self,
        painter: QPainter,
        rect: QRectF,
        palette: dict,
        x_poupe: float,
        x_etrave: float,
        taille: float,
    ) -> None:
        """Dessine l'écume le long de la coque, plus haute à l'étrave."""

        n = 26
        haut, bas = [], []
        for i in range(n + 1):
            t = i / n
            x = x_poupe + (x_etrave - x_poupe) * t
            y = self.surface(rect, self.RANGEE_VOILIER, x)
            frise = math.sin(t * 22 - self._temps * 1.6) * taille * 0.004
            haut.append(QPointF(x, y - taille * (0.006 + 0.016 * t**8) + frise))
            creux = 0.012 + 0.016 * (2 * t - 1) ** 2
            creux *= min(1.0, 7 * (1 - t)) ** 0.6
            bas.append(QPointF(x, y + taille * creux - frise * 0.6))

        ecume = QPainterPath(haut[0])
        for point in haut[1:] + bas[::-1]:
            ecume.lineTo(point)
        ecume.closeSubpath()
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(translucide(palette["ecume"], 235))
        painter.drawPath(ecume)

    # 1.5 -- Ressac ------------------------------------------------------------

    def dessiner_ressac(
        self, painter: QPainter, rect: QRectF, palette: dict, quai: float
    ) -> None:
        """Dessine l'eau qui vient lécher le pied du quai, puis se retire."""

        n = 36
        flux = 0.5 + 0.5 * math.sin(self._temps * 0.55 - 7.0)
        for retard, alpha in ((0.0, 120), (0.9, 60)):
            bord = QPainterPath(QPointF(rect.left(), quai + 2))
            for i in range(n + 1):
                t = i / n
                onde = math.sin(t * 23 - self._temps * 0.5 + retard * 2)
                onde += 0.5 * math.sin(t * 41 + self._temps * 0.4)
                portee = 0.012 + 0.010 * flux + 0.0045 * onde + 0.008 * retard
                bord.lineTo(
                    rect.left() + rect.width() * t, quai - rect.height() * portee
                )
            bord.lineTo(rect.right(), quai + 2)
            bord.closeSubpath()
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(translucide(palette["ecume"], alpha))
            painter.drawPath(bord)
