################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_6/onglet_4_6_2                   #
# Onglet 4.6.2.5 – Port : quai, pontons, pancartes et barques                  #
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
    QPolygonF,
    QRadialGradient,
)

from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_2.onglet_4_6_2_2_lumiere import (
    Lumiere,
)
from _4_Interface._4_2_Style._4_2_1_style_principal import renvoyer_couleur_texte
from _4_Interface._4_3_Dessins._4_3_2_Mer._4_3_2_00_outils import (
    crayon,
    translucide,
)
from _4_Interface._4_3_Dessins._4_3_4_Transports._4_3_4_7_voilier import ecrire_dans

# 1 -- Classe du port ----------------------------------------------------------


class Port:
    """
    Port vu depuis le quai, face au large.

    Un ponton en bois par année part du quai : sa longueur est proportionnelle
    au nombre de voyages, à raison d'une planche (ou plus) par voyage. L'année
    est gravée à son pied, et une pancarte suspendue au bout porte le nombre.
    """

    # Hauteurs, en parts de la carte depuis le haut
    HORIZON = 0.29
    PONTON_MAX = 0.660
    QUAI = 0.875

    # Sous ce nombre de voyages, le plus long ponton n'occupe pas toute la place
    ECHELLE_MIN = 5

    BOIS = ("#A5764F", "#B28259", "#9A6C48", "#AC7C55", "#BA8B62")
    BARQUES = (
        # (écart entre deux pontons, couleur)
        (0, "#E8604A"),
        (2, "#2F8C96"),
        (4, "#F2B441"),
    )

    def __init__(self) -> None:

        rng = random.Random()
        self._temps = rng.uniform(0.0, 60.0)
        self._teintes = [rng.randrange(len(self.BOIS)) for _ in range(97)]

    def avancer(self, delta_s: float) -> None:
        self._temps += delta_s

    # 1.1 -- Géométrie ---------------------------------------------------------

    @staticmethod
    def _point(rect: QRectF, x: float, y: float) -> QPointF:
        """
        Point de l'eau : x en parts de la largeur, y en pixels.

        Vers le large, les pontons se resserrent un peu. Leur hauteur, elle,
        n'est pas déformée : deux longueurs se comparent d'un coup d'œil.
        """

        quai = rect.top() + rect.height() * Port.QUAI
        recul = (quai - y) / max(1.0, rect.height() * (Port.QUAI - Port.HORIZON))
        x = 0.5 + (x - 0.5) * (1 - 0.13 * recul)
        return QPointF(rect.left() + rect.width() * x, y)

    @staticmethod
    def _axe(i: float, n: int) -> float:
        """Abscisse du ponton i, en part de la largeur."""

        return 0.045 + 0.91 * (i + 0.5) / n

    @staticmethod
    def _demi_largeur(n: int) -> float:
        return 0.91 / n * 0.235

    def _bout(self, rect: QRectF, valeur: float, echelle: float) -> float:
        """Ordonnée du bout d'un ponton."""

        quai = rect.top() + rect.height() * self.QUAI
        longueur = rect.height() * (self.QUAI - self.PONTON_MAX)
        return quai - longueur * valeur / max(echelle, self.ECHELLE_MIN)

    def ponton_sous(
        self, rect: QRectF, pos: QPointF, valeurs: list, echelle: float
    ) -> int | None:
        """Numéro du ponton sous la souris, pancarte et année comprises."""

        n = len(valeurs)
        portique = self.cote(rect) * 0.13
        for i, valeur in enumerate(valeurs):
            y = self._bout(rect, valeur, echelle) - portique
            axe = self._point(rect, self._axe(i, n), max(pos.y(), y)).x()
            if abs(pos.x() - axe) < 0.5 * 0.91 / n * rect.width() and pos.y() >= y:
                return i
        return None

    def emprises(
        self, rect: QRectF, valeurs: list, echelle: float
    ) -> list[tuple[float, float, float]]:
        """Bords gauche et droit de chaque ponton, et haut de son portique."""

        n, cote = len(valeurs), self.cote(rect)
        places = []
        for i, valeur in enumerate(valeurs):
            gauche, droite, haut = self._portique(rect, i, n, valeur, echelle)
            places.append(
                (
                    gauche.x() - cote * 0.025,
                    droite.x() + cote * 0.025,
                    haut.y() - cote * 0.010,
                )
            )
        return places

    @staticmethod
    def cote(rect: QRectF) -> float:
        """Taille de référence des détails, dans une carte large ou étroite."""

        return min(rect.height(), rect.width() * 0.70)

    # 1.2 -- Pontons -----------------------------------------------------------

    def dessiner_pontons(
        self,
        painter: QPainter,
        rect: QRectF,
        palette: dict,
        valeurs: list,
        echelle: float,
    ) -> None:
        """
        Dessine les pontons, du quai vers le large.

        echelle : nombre de voyages du plus long ponton possible.
        """

        eclairer = Lumiere(palette)
        cote = self.cote(rect)
        quai = rect.top() + rect.height() * self.QUAI
        n = len(valeurs)
        demi = self._demi_largeur(n)

        # Une planche par voyage, ou plusieurs quand elles seraient trop larges
        pas = quai - self._bout(rect, 1, echelle)
        pas /= max(1, math.ceil(pas / (cote * 0.034)))

        for i, valeur in enumerate(valeurs):
            bout = self._bout(rect, valeur, echelle)
            if quai - bout < 0.5:
                continue
            axe = self._axe(i, n)

            def planche(y_haut: float, y_bas: float, marge: float = 0.0) -> QPolygonF:
                d = demi + marge
                return QPolygonF(
                    [
                        self._point(rect, axe - d, y_haut),
                        self._point(rect, axe + d, y_haut),
                        self._point(rect, axe + d, y_bas),
                        self._point(rect, axe - d, y_bas),
                    ]
                )

            # Ombre sur l'eau, puis poutres qui dépassent sous les planches
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(translucide("#04182E", 85))
            painter.drawPolygon(
                planche(bout, quai).translated(cote * 0.018, cote * 0.016)
            )
            painter.setBrush(eclairer("#5C3A24"))
            painter.drawPolygon(planche(bout - cote * 0.006, quai, 0.004))

            y, j = quai, 0
            while y > bout + 0.3:
                y_haut = max(bout, y - pas)
                bois = self.BOIS[self._teintes[(i * 17 + j) % len(self._teintes)]]
                painter.setBrush(eclairer(bois))
                painter.drawPolygon(planche(y_haut + min(0.7, pas * 0.16), y))
                painter.setPen(crayon(translucide(eclairer("#E3BE96"), 120), 0.6))
                painter.drawLine(
                    self._point(rect, axe - demi, y_haut + 1.1),
                    self._point(rect, axe + demi, y_haut + 1.1),
                )
                painter.setPen(Qt.PenStyle.NoPen)
                y, j = y - pas, j + 1

            # Pieux, par paires, à intervalles réguliers depuis le portique du bout
            y = bout + cote * 0.117
            while y < quai - cote * 0.02:
                for cote_pieu in (-1, 1):
                    self._dessiner_pieu(
                        painter,
                        self._point(rect, axe + cote_pieu * (demi + 0.003), y),
                        cote,
                        eclairer,
                    )
                y += cote * 0.105

            painter.setOpacity(min(1.0, valeur))
            self._dessiner_portique(
                painter, cote, *self._portique(rect, i, n, valeur, echelle), eclairer
            )
            painter.setOpacity(1.0)

    @staticmethod
    def _dessiner_pieu(
        painter: QPainter, pied: QPointF, cote: float, eclairer: Lumiere
    ) -> None:
        """Dessine un pieu d'amarrage, avec sa tête claire."""

        demi, haut = cote * 0.0100, cote * 0.036
        corps = QLinearGradient(pied.x() - demi, 0, pied.x() + demi, 0)
        corps.setColorAt(0.0, eclairer("#9A7050"))
        corps.setColorAt(1.0, eclairer("#4E3120"))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(corps)
        painter.drawRoundedRect(
            QRectF(pied.x() - demi, pied.y() - haut, 2 * demi, haut * 1.35), demi, demi
        )
        painter.setBrush(eclairer("#E9EEF4"))
        painter.drawEllipse(
            QPointF(pied.x(), pied.y() - haut + demi * 0.4), demi * 1.05, demi * 0.65
        )

    # 1.3 -- Barques -----------------------------------------------------------

    def dessiner_barques(
        self, painter: QPainter, rect: QRectF, palette: dict, n: int
    ) -> None:
        """Dessine quelques barques amarrées au quai, simple décor."""

        eclairer = Lumiere(palette)
        cote = self.cote(rect)
        quai = rect.top() + rect.height() * self.QUAI

        for i, couleur in self.BARQUES:
            if i + 1 >= n:
                continue
            phase = self._temps * 0.62 + i * 1.7
            centre = self._point(rect, self._axe(i + 0.5, n), quai - cote * 0.085)
            centre += QPointF(
                cote * 0.010 * math.sin(phase * 0.7), cote * 0.009 * math.sin(phase)
            )

            painter.setPen(crayon(translucide(eclairer("#E4D6C0"), 210), cote * 0.005))
            painter.drawLine(
                centre + QPointF(0, cote * 0.045), QPointF(centre.x(), quai + 1)
            )
            painter.save()
            painter.translate(centre)
            painter.rotate(6.0 * math.sin(phase * 0.8 + 0.6))
            painter.scale(cote * 0.125, cote * 0.125)

            coque = QPainterPath(QPointF(0, -0.50))
            coque.cubicTo(0.24, -0.30, 0.25, 0.10, 0.17, 0.42)
            coque.quadTo(0, 0.48, -0.17, 0.42)
            coque.cubicTo(-0.25, 0.10, -0.24, -0.30, 0, -0.50)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(translucide("#04182E", 80))
            painter.drawPath(coque.translated(0.07, 0.06))
            painter.setPen(crayon(eclairer("#FFFFFF"), 0.055))
            painter.setBrush(eclairer(couleur))
            painter.drawPath(coque)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(eclairer("#7A5236"))
            painter.scale(0.68, 0.74)
            painter.drawPath(coque)
            painter.setPen(crayon(eclairer("#D9A877"), 0.10))
            painter.drawLine(QPointF(-0.17, -0.10), QPointF(0.17, -0.10))
            painter.drawLine(QPointF(-0.17, 0.20), QPointF(0.17, 0.20))
            # Rames, rentrées dans la barque
            painter.setPen(crayon(eclairer("#F0DCC0"), 0.045))
            painter.drawLine(QPointF(-0.06, -0.30), QPointF(-0.09, 0.36))
            painter.drawLine(QPointF(0.07, -0.26), QPointF(0.09, 0.38))
            painter.restore()

    # 1.4 -- Quai --------------------------------------------------------------

    def dessiner_quai(
        self, painter: QPainter, rect: QRectF, palette: dict, annees: list
    ) -> None:
        """Dessine le quai de pierre, avec l'année gravée au pied du ponton."""

        eclairer = Lumiere(palette)
        cote = self.cote(rect)
        haut = rect.top() + rect.height() * self.QUAI
        n = len(annees)

        pierre = QLinearGradient(0, haut, 0, rect.bottom())
        pierre.setColorAt(0.0, eclairer("#C9D5E0"))
        pierre.setColorAt(1.0, eclairer("#A3B4C5"))
        painter.fillRect(
            QRectF(rect.left(), haut, rect.width(), rect.bottom() - haut), pierre
        )
        # Une grande dalle par année ; leurs joints portent les bollards
        joint = translucide(eclairer("#6F8498"), 130)
        painter.setPen(crayon(joint, cote * 0.005))
        joints = [
            rect.left() + rect.width() * self._axe(i - 0.5, n) for i in range(1, n)
        ]
        for x in joints:
            painter.drawLine(QPointF(x, haut), QPointF(x, rect.bottom()))
        painter.setPen(crayon(eclairer("#EDF3F8"), cote * 0.014))
        painter.drawLine(
            QPointF(rect.left(), haut + cote * 0.004),
            QPointF(rect.right(), haut + cote * 0.004),
        )

        painter.setPen(Qt.PenStyle.NoPen)
        for x in joints:
            painter.setBrush(translucide("#04182E", 50))
            painter.drawEllipse(
                QPointF(x + cote * 0.006, haut + cote * 0.036),
                cote * 0.022,
                cote * 0.009,
            )
            fonte = QLinearGradient(x - cote * 0.014, 0, x + cote * 0.014, 0)
            fonte.setColorAt(0.0, eclairer("#5B738F"))
            fonte.setColorAt(1.0, eclairer("#22364E"))
            painter.setBrush(fonte)
            painter.drawRoundedRect(
                QRectF(x - cote * 0.010, haut, cote * 0.020, cote * 0.036),
                cote * 0.006,
                cote * 0.006,
            )
            painter.drawRoundedRect(
                QRectF(
                    x - cote * 0.017, haut - cote * 0.008, cote * 0.034, cote * 0.016
                ),
                cote * 0.008,
                cote * 0.008,
            )

        # Cordage lové au pied du deuxième bollard
        if n > 2:
            centre = QPointF(joints[1], haut + cote * 0.060)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(translucide("#04182E", 45))
            painter.drawEllipse(centre + QPointF(1, 1.5), cote * 0.028, cote * 0.014)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            for rayon in (1.0, 0.72, 0.44):
                for couleur, trait in (("#8A6A45", 0.0095), ("#E5CDA2", 0.0055)):
                    painter.setPen(crayon(eclairer(couleur), cote * trait))
                    painter.drawEllipse(
                        centre, cote * 0.025 * rayon, cote * 0.0115 * rayon
                    )

        encre = QColor(
            renvoyer_couleur_texte(style=0, couleur=eclairer("#B4C3D2").name())
        )
        zone_h = rect.bottom() - haut
        for i, annee in enumerate(annees):
            x = rect.left() + rect.width() * self._axe(i, n)
            actuelle = i == n - 1
            ecrire_dans(
                painter,
                QRectF(
                    x - rect.width() * 0.06,
                    haut + zone_h * 0.31,
                    rect.width() * 0.12,
                    min(zone_h * 0.36, cote * 0.046),
                ),
                str(annee),
                translucide(encre, 255 if actuelle else 190),
                graisse=QFont.Weight.Bold if actuelle else QFont.Weight.DemiBold,
            )

    def dessiner_mouette(
        self, painter: QPainter, rect: QRectF, palette: dict, n: int
    ) -> None:
        """Dessine une mouette posée sur un bollard, qui tourne la tête."""

        if n < 5:
            return

        eclairer = Lumiere(palette)
        cote = self.cote(rect)
        # Elle regarde longtemps d'un côté, puis tourne la tête sans se presser
        regard = max(-1.0, min(1.0, 3.2 * math.sin(self._temps * 0.42)))
        souffle = 0.012 * math.sin(self._temps * 1.3)

        painter.save()
        painter.translate(
            rect.left() + rect.width() * self._axe(3 - 0.5 + 1, n),
            rect.top() + rect.height() * self.QUAI - cote * 0.007,
        )
        painter.scale(cote * 0.062, cote * 0.062)

        painter.setPen(crayon(eclairer("#E89A3C"), 0.05))
        painter.drawLine(QPointF(-0.06, 0.0), QPointF(-0.05, -0.18))
        painter.drawLine(QPointF(0.08, 0.0), QPointF(0.06, -0.18))
        painter.setPen(Qt.PenStyle.NoPen)

        corps = QPainterPath(QPointF(0.30, -0.52))
        corps.cubicTo(0.34, -0.22, 0.10, -0.10, -0.14, -0.16)
        corps.cubicTo(-0.34, -0.20, -0.52, -0.22, -0.66, -0.20)
        corps.cubicTo(-0.46, -0.36, -0.20, -0.56, 0.06, -0.62 - souffle)
        corps.closeSubpath()
        painter.setBrush(eclairer.toile("#FFFFFF"))
        painter.drawPath(corps)
        aile = QPainterPath(QPointF(0.10, -0.50 - souffle))
        aile.cubicTo(0.08, -0.26, -0.20, -0.22, -0.64, -0.20)
        aile.cubicTo(-0.44, -0.34, -0.20, -0.54, 0.10, -0.50 - souffle)
        painter.setBrush(eclairer("#A9B8C8"))
        painter.drawPath(aile)
        painter.setBrush(eclairer("#2B3646"))
        painter.drawPolygon(
            QPolygonF(
                [QPointF(-0.66, -0.20), QPointF(-0.44, -0.29), QPointF(-0.40, -0.21)]
            )
        )

        # Tête : le bec glisse d'un côté à l'autre
        tete = QPointF(0.19, -0.74 - souffle)
        painter.setBrush(eclairer.toile("#FFFFFF"))
        painter.drawEllipse(tete + QPointF(0, 0.10), 0.13, 0.18)
        painter.drawEllipse(tete, 0.155, 0.145)
        painter.setBrush(eclairer("#F2A93C"))
        pointe = tete + QPointF(0.30 * regard, 0.05)
        painter.drawPolygon(
            QPolygonF(
                [
                    tete + QPointF(0.10 * regard - 0.03, -0.02),
                    pointe,
                    tete + QPointF(0.10 * regard + 0.03, 0.08),
                    tete + QPointF(0.10 * regard - 0.03, 0.08),
                ]
            )
        )
        painter.setBrush(QColor("#1B2430"))
        painter.drawEllipse(tete + QPointF(0.055 * regard, -0.035), 0.026, 0.026)
        painter.restore()

    # 1.5 -- Portiques et pancartes --------------------------------------------

    def _portique(
        self, rect: QRectF, i: int, n: int, valeur: float, echelle: float
    ) -> tuple[QPointF, QPointF, QPointF]:
        """Pieds gauche et droit du portique du ponton i, et milieu de sa poutre."""

        cote = self.cote(rect)
        bout = self._bout(rect, valeur, echelle) + cote * 0.010
        axe, demi = self._axe(i, n), self._demi_largeur(n) + 0.003
        gauche = self._point(rect, axe - demi, bout)
        droite = self._point(rect, axe + demi, bout)

        return gauche, droite, (gauche + droite) / 2 - QPointF(0, cote * 0.122)

    def _dessiner_portique(
        self,
        painter: QPainter,
        cote: float,
        gauche: QPointF,
        droite: QPointF,
        haut: QPointF,
        eclairer: Lumiere,
    ) -> None:
        """Dessine les deux poteaux en bois et la poutre qui les relie."""

        painter.setPen(Qt.PenStyle.NoPen)
        for pied in (gauche, droite):
            poteau = QLinearGradient(
                pied.x() - cote * 0.009, 0, pied.x() + cote * 0.009, 0
            )
            poteau.setColorAt(0.0, eclairer("#A87C5A"))
            poteau.setColorAt(1.0, eclairer("#54351F"))
            painter.setBrush(poteau)
            painter.drawRect(
                QRectF(
                    pied.x() - cote * 0.008,
                    haut.y(),
                    cote * 0.016,
                    pied.y() - haut.y() + cote * 0.012,
                )
            )

        poutre = QRectF(0, 0, droite.x() - gauche.x() + cote * 0.050, cote * 0.020)
        poutre.moveCenter(haut)
        painter.setBrush(eclairer("#5E3C25"))
        painter.drawRoundedRect(poutre, cote * 0.006, cote * 0.006)
        painter.setBrush(eclairer("#B98A62"))
        painter.drawRoundedRect(
            poutre.adjusted(0, 0, 0, -poutre.height() * 0.55),
            cote * 0.005,
            cote * 0.005,
        )

    def dessiner_pancartes(
        self,
        painter: QPainter,
        rect: QRectF,
        palette: dict,
        valeurs: list,
        echelle: float,
    ) -> None:
        """
        Suspend à chaque portique une pancarte en bois, qui se balance à peine.

        Elle porte le nombre de voyages de l'année.
        """

        eclairer, nuit = Lumiere(palette), palette["nuit"]
        cote = self.cote(rect)
        n = len(valeurs)

        for i, valeur in enumerate(valeurs):
            if valeur <= 0:
                continue
            # Le portique se dévoile avec la première planche
            painter.setOpacity(min(1.0, valeur))
            gauche, droite, haut = self._portique(rect, i, n, valeur, echelle)

            # La nuit, une lanterne l'éclaire
            if nuit > 0.02:
                lueur = haut + QPointF(0, cote * 0.045)
                force = nuit * (0.90 + 0.10 * math.sin(self._temps * 1.3 + i * 2.0))
                rayon = cote * 0.115
                halo = QRadialGradient(lueur, rayon)
                halo.setColorAt(0.0, translucide("#FFD98C", round(120 * force)))
                halo.setColorAt(1.0, translucide("#FFD98C", 0))
                painter.setPen(Qt.PenStyle.NoPen)
                painter.setBrush(halo)
                painter.drawEllipse(lueur, rayon, rayon)

            painter.save()
            painter.translate(haut + QPointF(0, cote * 0.008))
            painter.rotate(1.7 * math.sin(self._temps * 0.75 + i * 1.1))
            l, h = droite.x() - gauche.x() - cote * 0.022, cote * 0.070
            y = cote * 0.013
            painter.setPen(crayon(eclairer("#D9C7AE"), cote * 0.005))
            for x in (-l * 0.32, l * 0.32):
                painter.drawLine(QPointF(x, 0), QPointF(x, y + cote * 0.004))

            # L'année en cours a sa pancarte peinte en rouge
            clair, fonce, bord = (
                ("#D9553B", "#B53F2A", "#8A2E1E")
                if i == n - 1
                else ("#7B4E30", "#5F3A22", "#40250F")
            )
            planche = QRectF(-l / 2, y, l, h)
            vernis = QLinearGradient(0, planche.top(), 0, planche.bottom())
            vernis.setColorAt(0.0, eclairer.toile(clair))
            vernis.setColorAt(1.0, eclairer.toile(fonce))
            painter.setPen(crayon(eclairer(bord), cote * 0.005))
            painter.setBrush(vernis)
            painter.drawRoundedRect(planche, cote * 0.010, cote * 0.010)
            ecrire_dans(
                painter,
                QRectF(-l * 0.42, y + h * 0.20, l * 0.84, h * 0.60),
                str(round(valeur)),
                QColor("#FFFFFF"),
            )
            painter.restore()
        painter.setOpacity(1.0)
