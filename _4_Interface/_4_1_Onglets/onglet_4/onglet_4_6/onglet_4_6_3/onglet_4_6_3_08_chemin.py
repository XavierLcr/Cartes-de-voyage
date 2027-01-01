################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_6/onglet_4_6_3                   #
# Onglet 4.6.3.8 – Chemin de campagne et limites des saisons                   #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import random

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QBrush, QColor, QLinearGradient, QPainter, QPainterPath, QPen

from _0_Utilitaires._0_02_couleurs import avec_alpha
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_2.onglet_4_6_2_2_lumiere import (
    Lumiere,
    LumiereGardee,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_3.onglet_4_6_3_02_trace import (
    Trace,
)
from _4_Interface._4_3_Dessins._4_3_0_outils import courbe

# Terre du chemin : lumière, ton moyen et ornières
_TERRES = {
    "hiver": ("#F1F6FD", "#D3E0F1", "#A9BEDC"),
    "printemps": ("#E3C79A", "#CBA473", "#A67F52"),
    "ete": ("#F0D9A6", "#DDBB80", "#BB955A"),
    "automne": ("#CFA674", "#B08050", "#875D38"),
}

# Herbe, neige ou feuilles qui gagnent les bords et le milieu du chemin
_BORDS = {
    "hiver": ("#FFFFFF", "#E6EFFA", "#D6E3F4"),
    "printemps": ("#7FC253", "#5FA544", "#A4DA72"),
    "ete": ("#C2B558", "#A09A44", "#DCCB72"),
    "automne": ("#D9762F", "#B98A3E", "#9A6E36"),
}


# 1 -- Chemin ------------------------------------------------------------------


def _fondu(trace: Trace, lumiere: Lumiere, rang: int, alpha: int = 255) -> QBrush:
    """
    Couleur du chemin d'un bout à l'autre, fondue d'une saison à la suivante.

    rang : place de la couleur dans ``_TERRES``.
    """

    rect, fondu = trace.rect, trace.pas * 0.45
    degrade = QLinearGradient(rect.left(), 0, rect.right(), 0)
    for i, etape in enumerate(trace.etapes):
        couleur = avec_alpha(lumiere(_TERRES[etape.saison][rang]), alpha)
        debut = etape.gauche + (fondu if i else 0)
        fin = etape.droite - (fondu if etape is not trace.etapes[-1] else 0)
        for x in (debut, fin):
            part = (x - rect.left()) / rect.width()
            degrade.setColorAt(min(1.0, max(0.0, part)), couleur)
    return QBrush(degrade)


def dessiner_chemin(painter: QPainter, trace: Trace, palette: dict) -> None:
    """Dessine le chemin de terre qui relie les saisons."""

    lumiere, rect, h = LumiereGardee(palette), trace.rect, trace.rect.height()
    demi, hasard = trace.DEMI_CHEMIN * h, random.Random(8)
    abscisses = [rect.left() + rect.width() * i / 60 for i in range(-1, 62)]

    def bande(haut: float, bas: float) -> QPainterPath:
        """Bande qui suit le chemin, entre deux écarts à son milieu."""

        forme = courbe([(x, trace.y_chemin(x) + haut) for x in abscisses])
        forme.connectPath(
            courbe([(x, trace.y_chemin(x) + bas) for x in reversed(abscisses)])
        )
        forme.closeSubpath()
        return forme

    # Talus dans l'ombre, chaussée de terre, puis lumière sur le bord proche
    painter.setPen(Qt.PenStyle.NoPen)
    painter.fillPath(bande(-demi * 1.16, demi * 1.10), _fondu(trace, lumiere, 2))
    painter.fillPath(bande(-demi * 0.96, demi), _fondu(trace, lumiere, 1))
    painter.fillPath(bande(demi * 0.10, demi * 0.92), _fondu(trace, lumiere, 0, 120))

    # Ornières, de part et d'autre du milieu
    for ecart, epaisseur in ((-0.42, 0.21), (0.44, 0.27)):
        ligne = courbe([(x, trace.y_chemin(x) + ecart * demi) for x in abscisses])
        painter.setBrush(Qt.BrushStyle.NoBrush)
        for decalage, rang, alpha in ((0.0, 2, 150), (0.13, 0, 170)):
            painter.setPen(
                QPen(
                    _fondu(trace, lumiere, rang, alpha),
                    demi * epaisseur * (1.0 if rang == 2 else 0.35),
                )
            )
            painter.drawPath(ligne.translated(0, decalage * demi))
    painter.setPen(Qt.PenStyle.NoPen)

    def saison(x: float) -> str:
        """Saison dont le chemin a l'aspect : elles se mêlent près d'une limite."""

        x += trace.pas * hasard.triangular(-0.40, 0.40)
        for etape in trace.etapes:
            if x < etape.droite:
                break
        return etape.saison

    def tache(x: float, ecart: float, rx: float, ry: float, couleur: str) -> None:
        painter.setBrush(lumiere(couleur))
        painter.drawEllipse(
            QPointF(x, trace.y_chemin(x) + ecart * demi), rx * h, ry * h
        )

    # Cailloux, puis herbe du milieu et bords irréguliers
    for _ in range(round(rect.width() / h * 60)):
        x = rect.left() + rect.width() * hasard.random()
        tache(
            x,
            hasard.uniform(-0.80, 0.85),
            hasard.uniform(0.0016, 0.0040),
            hasard.uniform(0.0012, 0.0026),
            _TERRES[saison(x)][hasard.choice((0, 2))],
        )
    for _ in range(round(rect.width() / h * 70)):
        x = rect.left() + rect.width() * hasard.random()
        tache(
            x,
            hasard.gauss(0.0, 0.07),
            hasard.uniform(0.004, 0.010),
            hasard.uniform(0.0018, 0.0036),
            hasard.choice(_BORDS[saison(x)]),
        )
    for ecart in (-1.10, 1.08):
        x = rect.left()
        while x < rect.right():
            rx = hasard.uniform(0.008, 0.022)
            tache(
                x,
                ecart + hasard.uniform(-0.08, 0.08),
                rx,
                hasard.uniform(0.0040, 0.0080),
                hasard.choice(_BORDS[saison(x)]),
            )
            x += rx * h * 1.1


# 2 -- Limites des saisons -----------------------------------------------------


def dessiner_limites(painter: QPainter, trace: Trace, palette: dict) -> None:
    """
    Dessine la limite entre deux saisons.

    Un filet blanc sépare les paysages ; le chemin, qui les relie, passe
    par-dessus.
    """

    h, rect = trace.rect.height(), trace.rect
    blanc, epaisseur = Lumiere(palette).toile("#FFFFFF"), trace.epaisseur_limite

    for etape in trace.etapes[1:]:
        x = etape.gauche
        milieu, demi = trace.y_chemin(x), trace.DEMI_CHEMIN * h
        for y0, y1 in (
            (rect.top(), milieu - demi * 1.12),
            (milieu + demi * 1.10, rect.bottom()),
        ):
            painter.fillRect(
                QRectF(x + epaisseur / 2, y0, h * 0.010, y1 - y0),
                QColor(20, 30, 60, 26),
            )
            painter.fillRect(QRectF(x - epaisseur / 2, y0, epaisseur, y1 - y0), blanc)
