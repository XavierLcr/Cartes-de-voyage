################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_6/onglet_4_6_2                   #
# Onglet 4.6.2.9 – Bagages des prochains départs, posés sur le quai            #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import math
from collections.abc import Callable

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QLinearGradient, QPainter, QPainterPath, QPixmap

from _0_Utilitaires._0_02_couleurs import avec_alpha
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_2.onglet_4_6_2_1_calculs import (
    Depart,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_2.onglet_4_6_2_2_lumiere import (
    Lumiere,
)
from _4_Interface._4_3_Dessins._4_3_0_outils import crayon

# Dégradé du haut vers le bas, puis renforts et contour de chaque bagage
CUIR = ("#C98A52", "#9C5F33", "#6E3E20", "#4A2813")
TOILE = ("#4E93A0", "#2C6A78", "#1C4A57", "#12333E")
CARTON = ("#E7705C", "#C24A3C", "#8C2F28", "#611D1B")
LAITON, LAITON_SOMBRE = "#E8C06A", "#8A6426"


# 1 -- Dessin d'un bagage ------------------------------------------------------


def _corps(
    painter: QPainter,
    zone: QRectF,
    rayon: float,
    couleurs: tuple,
    eclairer: Lumiere,
) -> QPainterPath:
    """Remplit un bagage de sa matière, et renvoie son contour."""

    contour = QPainterPath()
    contour.addRoundedRect(zone, rayon, rayon)
    matiere = QLinearGradient(0, zone.top(), 0, zone.bottom())
    matiere.setColorAt(0.0, eclairer.toile(couleurs[0]))
    matiere.setColorAt(1.0, eclairer.toile(couleurs[1]))
    painter.fillPath(contour, matiere)
    return contour


def _autocollant(
    painter: QPainter, zone: QRectF, drapeau: QPixmap | None, nuit: float
) -> None:
    """Colle le drapeau de la destination, un peu assombri la nuit."""

    if drapeau is None or drapeau.isNull():
        return

    facteur = min(zone.width() / drapeau.width(), zone.height() / drapeau.height())
    image = QRectF(0, 0, drapeau.width() * facteur, drapeau.height() * facteur)
    image.moveCenter(zone.center())
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(avec_alpha("#FFFFFF", 235))
    painter.drawRoundedRect(image.adjusted(-0.8, -0.8, 0.8, 0.8), 0.8, 0.8)
    painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
    painter.drawPixmap(image, drapeau, QRectF(drapeau.rect()))
    if nuit > 0.02:
        painter.setBrush(avec_alpha("#16204A", round(115 * nuit)))
        painter.drawRoundedRect(image.adjusted(-0.8, -0.8, 0.8, 0.8), 0.8, 0.8)


def _dessiner_valise(
    painter: QPainter, drapeau: QPixmap | None, temps: float, nuit: float, e: Lumiere
) -> None:
    """Valise de cuir debout, avec son étiquette qui bouge au vent."""

    zone = QRectF(-15.5, -22, 31, 22)

    # Poignée
    poignee = QPainterPath(QPointF(-5.2, -21.5))
    poignee.cubicTo(-5.2, -26.4, -3.6, -26.4, 0, -26.4)
    poignee.cubicTo(3.6, -26.4, 5.2, -26.4, 5.2, -21.5)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    for couleur, trait in ((CUIR[3], 2.3), (CUIR[1], 1.2)):
        painter.setPen(crayon(e(couleur), trait))
        painter.drawPath(poignee)

    contour = _corps(painter, zone, 2.8, CUIR, e)

    # Coins renforcés
    coins = QPainterPath()
    for x in (zone.left(), zone.right()):
        for y in (zone.top(), zone.bottom()):
            coins.addEllipse(QPointF(x, y), 4.6, 4.6)
    painter.fillPath(contour.intersected(coins), e(CUIR[2]))

    # Deux sangles et leurs boucles
    for x in (-11.4, 8.4):
        sangle = QRectF(x, zone.top(), 3.0, zone.height())
        painter.fillRect(sangle, e(CUIR[2]))
        painter.fillRect(
            QRectF(x, zone.top(), 0.8, zone.height()), avec_alpha("#FFFFFF", 34)
        )
        painter.setPen(crayon(e(LAITON_SOMBRE), 0.4))
        painter.setBrush(e.toile(LAITON))
        painter.drawRoundedRect(QRectF(x - 0.6, -18.2, 4.2, 3.4), 0.7, 0.7)
        painter.fillRect(QRectF(x + 0.7, -17.2, 1.6, 1.4), e(CUIR[3]))

    # Reflet du bord haut, puis contour
    painter.setPen(crayon(avec_alpha(e("#F3CFA0"), 150), 0.7))
    painter.drawLine(QPointF(-12, -20.9), QPointF(12, -20.9))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(crayon(e(CUIR[3]), 0.8))
    painter.drawPath(contour)

    _autocollant(painter, QRectF(-7.2, -15.6, 14.4, 10.4), drapeau, nuit)

    # Étiquette de papier, pendue à la poignée
    painter.save()
    painter.translate(4.6, -23.4)
    painter.rotate(-16 + 7 * math.sin(temps * 1.1) + 3 * math.sin(temps * 2.3))
    painter.setPen(crayon(e("#E9DCC4"), 0.6))
    painter.drawLine(QPointF(0, 0), QPointF(0, 2.6))
    etiquette = QPainterPath(QPointF(0, 2.0))
    for x, y in ((2.2, 3.8), (2.2, 9.4), (-2.2, 9.4), (-2.2, 3.8)):
        etiquette.lineTo(x, y)
    etiquette.closeSubpath()
    painter.setPen(crayon(e("#9C8A68"), 0.4))
    painter.setBrush(e.toile("#FBF3E0"))
    painter.drawPath(etiquette)
    painter.setPen(crayon(avec_alpha(e("#6E5B3E"), 170), 0.5))
    for y in (5.8, 7.4):
        painter.drawLine(QPointF(-1.2, y), QPointF(1.2, y))
    painter.restore()


def _dessiner_mallette(
    painter: QPainter, drapeau: QPixmap | None, temps: float, nuit: float, e: Lumiere
) -> None:
    """Mallette de toile couchée, vue par sa tranche."""

    zone = QRectF(-12.5, -10.5, 25, 10.5)
    contour = _corps(painter, zone, 2.2, TOILE, e)
    for x in (zone.left(), zone.right() - 3.4):
        bande = QPainterPath()
        bande.addRect(QRectF(x, zone.top(), 3.4, zone.height()))
        painter.fillPath(contour.intersected(bande), e(TOILE[2]))

    # Jointure des deux coques, et fermoirs
    painter.setPen(crayon(e(TOILE[3]), 0.7))
    painter.drawLine(QPointF(-12, -7.6), QPointF(12, -7.6))
    painter.setPen(crayon(e(LAITON_SOMBRE), 0.35))
    painter.setBrush(e.toile(LAITON))
    for x in (-8.0, 5.8):
        painter.drawRoundedRect(QRectF(x, -8.8, 2.2, 2.8), 0.5, 0.5)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(crayon(e(TOILE[3]), 0.8))
    painter.drawPath(contour)

    _autocollant(painter, QRectF(-4.6, -6.9, 9.2, 5.8), drapeau, nuit)


def _dessiner_carton_a_chapeau(
    painter: QPainter, drapeau: QPixmap | None, temps: float, nuit: float, e: Lumiere
) -> None:
    """Carton à chapeau rond, noué d'un ruban."""

    _corps(painter, QRectF(-8.5, -11, 17, 11), 1.6, CARTON, e)
    painter.fillRect(QRectF(-1.3, -11, 2.6, 11), e.toile("#FFF1DC"))
    couvercle = _corps(painter, QRectF(-9.3, -13.4, 18.6, 4.2), 1.4, CARTON, e)
    painter.fillRect(QRectF(-1.3, -13.4, 2.6, 4.2), e.toile("#FFF1DC"))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(crayon(e(CARTON[3]), 0.7))
    painter.drawPath(couvercle)
    painter.drawLine(QPointF(-8.5, -9), QPointF(-8.5, -1))
    painter.drawLine(QPointF(8.5, -9), QPointF(8.5, -1))

    # Nœud du ruban
    painter.setPen(crayon(e("#C9B594"), 0.4))
    painter.setBrush(e.toile("#FFF1DC"))
    for cote in (-1, 1):
        boucle = QPainterPath(QPointF(0, -13.6))
        boucle.cubicTo(cote * 2.0, -17.6, cote * 6.4, -17.0, cote * 5.0, -14.6)
        boucle.cubicTo(cote * 4.2, -13.2, cote * 1.6, -13.2, 0, -13.6)
        painter.drawPath(boucle)
    _autocollant(painter, QRectF(-7.6, -7.6, 7.6, 5.0), drapeau, nuit)


# 2 -- Pile de bagages ---------------------------------------------------------


class Bagages:
    """
    Bagages des départs des prochaines semaines, prêts à embarquer.

    Un bagage par départ, du plus proche au plus lointain : une valise, puis une
    mallette et un carton à chapeau posés dessus. Le drapeau de la destination y
    est collé.
    """

    # Dessin et hauteur de chaque bagage, pour une carte de TAILLE pixels
    PILE = (
        (_dessiner_valise, 22.0),
        (_dessiner_mallette, 10.5),
        (_dessiner_carton_a_chapeau, 16.0),
    )
    TAILLE = 284
    DEMI_LARGEUR = 16.0

    def __init__(self, charger_drapeau: Callable[[str], QPixmap | None]) -> None:
        self._charger_drapeau = charger_drapeau
        self.departs: list[Depart] = []

    def _pied(self, rect: QRectF, cote: float, quai: float) -> QPointF:
        """Milieu du bas de la valise, au bout du quai, à droite de l'année."""

        return QPointF(rect.right() - cote * 0.071, quai + cote * 0.036)

    def zone(self, rect: QRectF, cote: float, quai: float) -> QRectF:
        """Place de la pile, vide s'il n'y a aucun départ."""

        k = cote / self.TAILLE
        pile = self.PILE[: len(self.departs)]
        hauteur = (sum(h for _, h in pile) + 5) * k if pile else 0
        pied = self._pied(rect, cote, quai)
        demi = self.DEMI_LARGEUR * k
        return QRectF(pied.x() - demi, pied.y() - hauteur, 2 * demi, hauteur)

    def dessiner(
        self,
        painter: QPainter,
        rect: QRectF,
        cote: float,
        quai: float,
        palette: dict,
        temps: float,
    ) -> None:
        """Dessine la pile. quai : ordonnée du bord du quai."""

        if not self.departs:
            return

        eclairer, k = Lumiere(palette), cote / self.TAILLE
        painter.save()
        painter.translate(self._pied(rect, cote, quai))
        painter.scale(k, k)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(avec_alpha("#04182E", 70))
        painter.drawEllipse(QPointF(0.8, -0.2), 17.5, 2.6)

        for depart, (dessiner, hauteur) in zip(self.departs, self.PILE):
            painter.save()
            drapeau = self._charger_drapeau(depart.pays) if depart.pays else None
            dessiner(painter, drapeau, temps, palette["nuit"], eclairer)
            painter.restore()
            painter.translate(0, -hauteur)
        painter.restore()
