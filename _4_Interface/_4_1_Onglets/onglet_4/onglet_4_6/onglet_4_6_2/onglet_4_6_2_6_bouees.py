################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_6/onglet_4_6_2                   #
# Onglet 4.6.2.6 – Bouées du chenal : bâbord et tribord                        #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import math

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QColor,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPolygonF,
    QRadialGradient,
)

from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_2.onglet_4_6_2_2_lumiere import (
    Lumiere,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_2.onglet_4_6_2_4_mer import (
    Mer,
)
from _4_Interface._4_3_Dessins._4_3_2_Mer._4_3_2_00_outils import (
    crayon,
    melanger,
    preparer,
    translucide,
)

# Couleurs d'une bouée : reflet, corps, ombre et contour, puis son feu
_COULEURS = {
    "tribord": (("#5FC98C", "#1F9A5B", "#0E5E39", "#0B4A2D"), "#3DFF9A"),
    "babord": (("#F58B6C", "#DE3B2B", "#8E2119", "#6E1A14"), "#FF5140"),
}


# 1 -- Dessin d'une bouée ------------------------------------------------------


def dessiner_bouee_chenal(
    painter: QPainter,
    flottaison: QPointF,
    taille: float,
    bord: str,
    inclinaison: float,
    eclat: float,
    eclairer: Lumiere,
) -> None:
    """
    Dessine une bouée de chenal, dont la forme dit le bord autant que la couleur.

    - tribord : verte et conique, surmontée d'un cône ;
    - bâbord : rouge et cylindrique, surmontée d'un cylindre.

    flottaison : milieu de la bouée, au ras de l'eau.
    taille : hauteur hors de l'eau, feu compris.
    eclat : force du feu, de 0 (éteint) à 1.
    """

    (reflet, corps, ombre, contour), feu = _COULEURS[bord]
    conique = bord == "tribord"

    def volume(demi: float) -> QLinearGradient:
        degrade = QLinearGradient(-demi, 0, demi, 0)
        for t, couleur in ((0.0, corps), (0.26, reflet), (0.55, corps), (1.0, ombre)):
            degrade.setColorAt(t, eclairer(couleur))
        return degrade

    preparer(painter, flottaison, taille)
    painter.rotate(inclinaison)

    # Mât en treillis, entre le flotteur et le voyant
    painter.setPen(crayon(eclairer("#33414F"), 0.030))
    pied, tete = (0.085, -0.36), (0.040, -0.86)
    for sens in (-1, 1):
        painter.drawLine(
            QPointF(sens * pied[0], pied[1]), QPointF(sens * tete[0], tete[1])
        )
    painter.setPen(crayon(eclairer("#4B5C6D"), 0.018))
    for y0, y1 in ((-0.44, -0.54), (-0.54, -0.64)):
        painter.drawLine(QPointF(-0.070, y0), QPointF(0.060, y1))
        painter.drawLine(QPointF(0.070, y0), QPointF(-0.060, y1))

    # Flotteur
    flotteur = QPainterPath()
    if conique:
        flotteur.moveTo(-0.285, 0.16)
        flotteur.lineTo(-0.275, -0.06)
        flotteur.quadTo(-0.265, -0.12, -0.235, -0.155)
        flotteur.lineTo(-0.075, -0.435)
        flotteur.quadTo(0.0, -0.500, 0.075, -0.435)
        flotteur.lineTo(0.235, -0.155)
        flotteur.quadTo(0.265, -0.12, 0.275, -0.06)
        flotteur.lineTo(0.285, 0.16)
        flotteur.closeSubpath()
    else:
        flotteur.addRoundedRect(QRectF(-0.255, -0.400, 0.510, 0.56), 0.045, 0.045)
    painter.setPen(crayon(eclairer(contour), 0.022))
    painter.setBrush(volume(0.28))
    painter.drawPath(flotteur)

    painter.save()
    painter.setClipPath(flotteur, Qt.ClipOperation.IntersectClip)
    painter.setPen(crayon(translucide(eclairer(contour), 150), 0.016))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    for y in (-0.150,) if conique else (-0.300, -0.130):
        joint = QPainterPath(QPointF(-0.30, y - 0.012))
        joint.quadTo(0.0, y + 0.026, 0.30, y - 0.012)
        painter.drawPath(joint)
    # Algues et eau qui remontent un peu sur le flotteur
    painter.fillRect(QRectF(-0.3, -0.035, 0.6, 0.2), translucide("#16382E", 110))
    painter.restore()
    if not conique:
        painter.setPen(crayon(eclairer(contour), 0.016))
        painter.setBrush(eclairer(reflet))
        painter.drawEllipse(QPointF(0, -0.392), 0.250, 0.036)

    # Voyant : la même forme, en petit
    painter.setPen(crayon(eclairer(contour), 0.020))
    painter.setBrush(volume(0.12))
    if conique:
        painter.drawPolygon(
            QPolygonF(
                [QPointF(-0.125, -0.640), QPointF(0.0, -0.850), QPointF(0.125, -0.640)]
            )
        )
    else:
        painter.drawRoundedRect(QRectF(-0.100, -0.840, 0.200, 0.200), 0.018, 0.018)

    # Feu, dans sa lanterne
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(eclairer("#33414F"))
    painter.drawRoundedRect(QRectF(-0.060, -0.890, 0.120, 0.036), 0.012, 0.012)
    painter.drawRoundedRect(QRectF(-0.045, -1.000, 0.090, 0.026), 0.012, 0.012)
    painter.setBrush(eclairer(melanger(reflet, feu, 0.45)))
    painter.drawRoundedRect(QRectF(-0.042, -0.980, 0.084, 0.094), 0.022, 0.022)
    if eclat > 0.01:
        centre = QPointF(0, -0.932)
        halo = QRadialGradient(centre, 0.62)
        for t, alpha in ((0.0, 235), (0.15, 150), (0.45, 52), (1.0, 0)):
            halo.setColorAt(t, translucide(feu, round(alpha * eclat)))
        painter.setBrush(halo)
        painter.drawEllipse(centre, 0.62, 0.62)
        painter.setBrush(translucide(feu, round(255 * eclat)))
        painter.drawRoundedRect(QRectF(-0.042, -0.980, 0.084, 0.094), 0.022, 0.022)
        painter.setBrush(translucide("#FFFFFF", round(230 * eclat)))
        painter.drawEllipse(centre, 0.022, 0.028)
    painter.restore()


# 2 -- Chenal ------------------------------------------------------------------


class Chenal:
    """
    Les deux bouées qui marquent l'entrée du port.

    Un bateau qui rentre laisse la rouge à bâbord et la verte à tribord. Vues du
    quai, la verte est donc à gauche et la rouge à droite. Leurs feux
    s'allument la nuit, l'un après l'autre.
    """

    # Place des bouées, en parts de la carte, et leur taille
    Y = 0.600
    PLACES = {"tribord": 0.352, "babord": 0.648}
    TAILLE = 0.132

    # Durée d'un éclat et de l'attente qui le suit, en secondes
    PERIODE_S = 5.2

    @classmethod
    def emprises(cls, rect: QRectF, cote: float) -> list[tuple[float, float]]:
        """Abscisses gauche et droite de chaque bouée."""

        demi = cls.TAILLE * cote * 0.34
        milieux = [rect.left() + rect.width() * x for x in cls.PLACES.values()]
        return [(x - demi, x + demi) for x in milieux]

    def dessiner(
        self,
        painter: QPainter,
        rect: QRectF,
        cote: float,
        palette: dict,
        mer: Mer,
        temps: float,
    ) -> None:
        """Dessine les deux bouées, à demi plongées dans l'eau, et leurs reflets."""

        eclairer, taille = Lumiere(palette), self.TAILLE * cote

        for i, (bord, part) in enumerate(self.PLACES.items()):
            x = rect.left() + rect.width() * part
            y = mer.surface(rect, self.Y, x)

            # Un éclat doux : le feu s'allume et s'éteint sans clignoter
            onde = 0.5 + 0.5 * math.sin(math.tau * (temps / self.PERIODE_S + i / 2))
            eclat = palette["nuit"] * (0.22 + 0.78 * onde**2)
            self._dessiner_reflet(painter, x, y, taille, bord, eclat, eclairer, temps)

            painter.save()
            painter.setClipPath(
                mer.hors_de_l_eau(rect, self.Y, x - taille, x + taille, taille * 0.05),
                Qt.ClipOperation.IntersectClip,
            )
            dessiner_bouee_chenal(
                painter,
                QPointF(x, y),
                taille,
                bord,
                inclinaison=0.8 * mer.pente(rect, self.Y, x, taille)
                + 4.0 * math.sin(temps * 0.85 + i * 2.2),
                eclat=eclat,
                eclairer=eclairer,
            )
            painter.restore()

            # Écume qui borde le flotteur
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(translucide(palette["ecume"], 200))
            for k in range(7):
                t = k / 6 * 2 - 1
                painter.drawEllipse(
                    QPointF(
                        x + taille * 0.30 * t,
                        y + taille * (0.075 - 0.030 * t * t),
                    ),
                    taille * (0.062 + 0.010 * math.sin(temps * 1.2 + 2 * k)),
                    taille * 0.020,
                )

    @staticmethod
    def _dessiner_reflet(
        painter: QPainter,
        x: float,
        y: float,
        taille: float,
        bord: str,
        eclat: float,
        eclairer: Lumiere,
        temps: float,
    ) -> None:
        """Dessine le reflet de la bouée et de son feu, en lames qui ondulent."""

        (_, corps, *_), feu = _COULEURS[bord]
        painter.setPen(Qt.PenStyle.NoPen)
        for k in range(8):
            t = k / 7
            demi = taille * (0.27 - 0.17 * t)
            ecart = taille * 0.055 * t * math.sin(temps * 1.0 - k * 1.1)
            lame = QRectF(
                x + ecart - demi,
                y + taille * (0.07 + 0.075 * k),
                2 * demi,
                taille * 0.055,
            )
            couches = [(eclairer(corps), 105 * (1 - t) ** 1.1)]
            if eclat > 0.01:
                couches.append(
                    (QColor(feu), 120 * eclat * (0.35 + 0.65 * t) * (1.15 - t))
                )
            for couleur, alpha in couches:
                painter.setBrush(translucide(couleur, round(alpha)))
                painter.drawRoundedRect(lame, taille * 0.027, taille * 0.027)
