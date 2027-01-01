################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_6/onglet_4_6_2                   #
# Onglet 4.6.2.3 – Côte : collines, village et phare                           #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import math
import random

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPolygonF,
    QRadialGradient,
)

from _0_Utilitaires._0_02_couleurs import avec_alpha, melanger
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_2.onglet_4_6_2_2_lumiere import (
    Lumiere,
)
from _4_Interface._4_3_Dessins._4_3_0_outils import crayon


# 1 -- Maisons du village ------------------------------------------------------


# (abscisse du milieu en part de la carte, largeur, hauteur du mur, genre, mur,
#  toit, volets) ; les tailles sont en parts de la taille de référence
MAISONS = (
    (0.268, 0.062, 0.036, "long", "#F6EFE6", "#C9604A", "#4E84A8"),
    (0.304, 0.040, 0.056, "pignon", "#BCD8E8", "#46627F", "#FFFFFF"),
    (0.338, 0.058, 0.042, "long", "#FFFFFF", "#D8694E", "#5E9A84"),
    (0.412, 0.044, 0.050, "pignon", "#F2C6B4", "#A94F3E", "#FFFFFF"),
    (0.450, 0.066, 0.034, "long", "#FBF7F0", "#4E6C8C", "#C8573F"),
    (0.862, 0.060, 0.038, "long", "#FFFFFF", "#46627F", "#4E84A8"),
    (0.898, 0.042, 0.058, "pignon", "#F6D9A8", "#C9604A", "#5E9A84"),
    (0.934, 0.050, 0.046, "pignon", "#D5E6DE", "#A94F3E", "#FFFFFF"),
    (0.974, 0.064, 0.036, "long", "#F2C6B4", "#D8694E", "#46627F"),
)

# Maisons dont la cheminée fume
FUMEES = (2, 5)

# Arbres du village : (abscisse, hauteur, genre)
ARBRES = (
    (0.236, 0.050, "rond"),
    (0.288, 0.040, "rond"),
    (0.322, 0.068, "pin"),
    (0.434, 0.044, "rond"),
    (0.486, 0.060, "pin"),
    (0.500, 0.040, "rond"),
    (0.828, 0.046, "rond"),
    (0.842, 0.070, "pin"),
    (0.916, 0.066, "pin"),
    (0.954, 0.042, "rond"),
)


# 2 -- Classe de la côte -------------------------------------------------------


class Cote:
    """
    Rivage d'en face : collines, petit village de pêcheurs et phare.

    Tout y est fixe, sauf la fumée des cheminées et, la nuit, les faisceaux du
    phare.
    """

    # Durée d'un tour de phare, en secondes
    TOUR_PHARE_S = 16

    def __init__(self, horizon: float) -> None:

        self._horizon = horizon
        self._temps = 0.0

    def avancer(self, delta_s: float) -> None:
        self._temps += delta_s

    # 2.1 -- Géométrie ---------------------------------------------------------

    @staticmethod
    def taille(rect: QRectF) -> float:
        """Taille de référence des détails, dans une carte large ou étroite."""

        return min(rect.height(), rect.width() * 0.70)

    def ligne(self, rect: QRectF) -> float:
        """Ordonnée de l'horizon."""

        return rect.top() + rect.height() * self._horizon

    def _pied_phare(self, rect: QRectF) -> QPointF:
        """Point où le phare est posé."""
        return QPointF(
            rect.left() + rect.width() * 0.098,
            self.ligne(rect) - self.taille(rect) * 0.040,
        )

    def lampe_phare(self, rect: QRectF) -> QPointF:
        return self._pied_phare(rect) - QPointF(0, self.taille(rect) * 0.2140 * 0.835)

    # 2.2 -- Rendu fixe --------------------------------------------------------

    def dessiner(self, painter: QPainter, rect: QRectF, palette: dict) -> None:
        """Dessine les collines, puis le village et le phare."""

        eclairer = Lumiere(palette)
        self._dessiner_collines(painter, rect, palette, eclairer)
        self._dessiner_village(painter, rect, palette["nuit"], eclairer)
        self._dessiner_rocher(painter, rect, eclairer)
        self._dessiner_maison_gardien(painter, rect, palette["nuit"], eclairer)

        painter.save()
        painter.translate(self._pied_phare(rect))
        painter.scale(self.taille(rect) * 0.2140, self.taille(rect) * 0.2140)
        self._dessiner_phare(painter, palette["nuit"], eclairer)
        painter.restore()

    def _dessiner_collines(
        self, painter: QPainter, rect: QRectF, palette: dict, eclairer: Lumiere
    ) -> None:
        """Dessine trois rangs de collines, noyés dans la brume du lointain."""

        cote, horizon = self.taille(rect), self.ligne(rect)
        rng = random.Random(5)
        painter.setPen(Qt.PenStyle.NoPen)

        for hauteurs, couleur, brume, arbres in (
            (
                (0.070, 0.098, 0.082, 0.060, 0.092, 0.118, 0.080, 0.052),
                "#7FA6C4",
                0.55,
                0,
            ),
            (
                (0.040, 0.050, 0.078, 0.088, 0.058, 0.046, 0.070, 0.084),
                "#5E93A0",
                0.32,
                0,
            ),
            (
                (0.052, 0.034, 0.040, 0.052, 0.034, 0.020, 0.036, 0.058),
                "#4E8F74",
                0.10,
                74,
            ),
        ):
            pas = rect.width() / (len(hauteurs) - 1)
            points = [
                QPointF(rect.left() + pas * k, horizon - cote * h)
                for k, h in enumerate(hauteurs)
            ]
            colline = QPainterPath(QPointF(rect.left(), horizon + 2))
            colline.lineTo(points[0])
            for a, b in zip(points, points[1:]):
                milieu = (a.x() + b.x()) / 2
                colline.cubicTo(QPointF(milieu, a.y()), QPointF(milieu, b.y()), b)
            colline.lineTo(rect.right(), horizon + 2)
            colline.closeSubpath()

            teinte = melanger(eclairer(couleur), palette["ciel_bas"], brume)
            pente = QLinearGradient(0, horizon - cote * max(hauteurs), 0, horizon)
            pente.setColorAt(0.0, melanger(teinte, eclairer("#F4F0C8"), 0.20))
            pente.setColorAt(1.0, melanger(teinte, eclairer("#1F4A4A"), 0.14))
            painter.setBrush(pente)
            painter.drawPath(colline)

            if not arbres:
                continue

            # Bosquets semés sur la colline la plus proche
            painter.save()
            painter.setClipPath(colline, Qt.ClipOperation.IntersectClip)
            for _ in range(arbres):
                centre = QPointF(
                    rect.left() + rect.width() * rng.random(),
                    horizon - cote * rng.uniform(0.004, 0.050),
                )
                r = cote * rng.uniform(0.004, 0.009)
                painter.setBrush(
                    avec_alpha(
                        eclairer(rng.choice(("#356B55", "#3F7A5C", "#6FA57C"))),
                        rng.randint(110, 190),
                    )
                )
                painter.drawEllipse(centre, r * 1.3, r)
            painter.restore()

    def _dessiner_village(
        self, painter: QPainter, rect: QRectF, nuit: float, eclairer: Lumiere
    ) -> None:
        """Dessine les maisons, l'église, les arbres et le muret du port."""

        cote, horizon = self.taille(rect), self.ligne(rect)
        sol = horizon - cote * 0.007

        def abscisse(x: float) -> float:
            return rect.left() + rect.width() * x

        # Arbres derrière les maisons
        for x, h, genre in ARBRES:
            self._dessiner_arbre(
                painter, QPointF(abscisse(x), sol), cote * h, genre, eclairer
            )

        self._dessiner_eglise(
            painter, QPointF(abscisse(0.376), sol), cote, nuit, eclairer
        )
        for k, (x, l, h, genre, mur, toit, volets) in enumerate(MAISONS):
            self._dessiner_maison(
                painter,
                QRectF(abscisse(x) - cote * l / 2, sol - cote * h, cote * l, cote * h),
                genre,
                (eclairer(mur), eclairer(toit), eclairer(volets)),
                nuit,
                eclairer,
                allumee=k % 3 != 1,
            )

        # Muret du port, au ras de l'eau
        painter.setPen(Qt.PenStyle.NoPen)
        for debut, fin in ((0.222, 0.516), (0.814, 1.01)):
            muret = QRectF(
                abscisse(debut), sol, rect.width() * (fin - debut), horizon - sol + 1
            )
            painter.setBrush(eclairer("#8E9DAC"))
            painter.drawRect(muret)
            painter.setBrush(eclairer("#D6DEE6"))
            painter.drawRect(muret.adjusted(0, 0, 0, -muret.height() * 0.65))

        # Mâts des barques de pêche, amarrées au muret
        for x, h, couleur in (
            (0.252, 0.044, "#E8604A"),
            (0.394, 0.052, "#2F8C96"),
            (0.468, 0.040, "#F2B441"),
            (0.880, 0.046, "#2F6CA8"),
        ):
            pied = QPointF(abscisse(x), horizon - cote * 0.002)
            painter.setPen(crayon(eclairer("#6B4A33"), cote * 0.0032))
            painter.drawLine(pied, pied - QPointF(0, cote * h))
            painter.setPen(crayon(avec_alpha(eclairer("#4C5A6E"), 150), cote * 0.0016))
            painter.drawLine(
                pied - QPointF(0, cote * h), pied + QPointF(cote * 0.018, -cote * 0.006)
            )
            coque = QPainterPath(pied + QPointF(-cote * 0.020, -cote * 0.008))
            coque.lineTo(pied + QPointF(cote * 0.022, -cote * 0.008))
            coque.lineTo(pied + QPointF(cote * 0.016, cote * 0.004))
            coque.lineTo(pied + QPointF(-cote * 0.016, cote * 0.004))
            coque.closeSubpath()
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(eclairer(couleur))
            painter.drawPath(coque)
            painter.setBrush(eclairer("#FFFFFF"))
            painter.drawRect(
                QRectF(
                    pied.x() - cote * 0.020,
                    pied.y() - cote * 0.0095,
                    cote * 0.042,
                    cote * 0.003,
                )
            )

    @staticmethod
    def _dessiner_arbre(
        painter: QPainter, pied: QPointF, h: float, genre: str, eclairer: Lumiere
    ) -> None:
        """Dessine un arbre rond ou un pin, avec sa face éclairée."""

        painter.setPen(crayon(eclairer("#6B4A33"), h * 0.09))
        painter.drawLine(pied, pied - QPointF(0, h * 0.45))
        painter.setPen(Qt.PenStyle.NoPen)

        if genre == "pin":
            for k in range(3):
                bas, demi = h * (0.18 + 0.24 * k), h * (0.27 - 0.065 * k)
                for couleur, part in (("#2F6350", 1.0), ("#4C8A68", 0.0)):
                    painter.setBrush(eclairer(couleur))
                    painter.drawPolygon(
                        QPolygonF(
                            [
                                pied + QPointF(-demi, -bas),
                                pied + QPointF(demi * part, -bas),
                                pied + QPointF(0, -bas - h * 0.36),
                            ]
                        )
                    )
            return

        for dx, dy, r, couleur in (
            (0.10, 0.62, 0.34, "#36704F"),
            (-0.12, 0.56, 0.30, "#447F5A"),
            (-0.06, 0.76, 0.24, "#5E9C6C"),
        ):
            painter.setBrush(eclairer(couleur))
            painter.drawEllipse(pied + QPointF(dx * h, -dy * h), r * h, r * h * 0.92)

    @staticmethod
    def _dessiner_fenetre(
        painter: QPainter, zone: QRectF, volets, nuit: float, eclairer: Lumiere
    ) -> None:
        """Dessine une fenêtre, ses volets et sa lumière du soir."""

        l = zone.width()
        if volets is not None:
            painter.setBrush(volets)
            for x in (zone.left() - l * 0.52, zone.right() + l * 0.04):
                painter.drawRect(QRectF(x, zone.top(), l * 0.48, zone.height()))
        painter.setBrush(eclairer("#55758F"))
        painter.drawRect(zone)
        if nuit > 0:
            painter.setBrush(avec_alpha("#FFD27A", round(255 * nuit)))
            painter.drawRect(zone)
        # Croisillon
        painter.setBrush(eclairer("#FFFFFF"))
        painter.drawRect(
            QRectF(zone.center().x() - l * 0.06, zone.top(), l * 0.12, zone.height())
        )
        painter.drawRect(
            QRectF(zone.left(), zone.top() + zone.height() * 0.44, l, l * 0.12)
        )

    def _dessiner_maison(
        self,
        painter: QPainter,
        mur: QRectF,
        genre: str,
        couleurs: tuple,
        nuit: float,
        eclairer: Lumiere,
        allumee: bool = True,
    ) -> None:
        """
        Dessine une maison.

        genre : "pignon" pour un toit pointu vu de face, "long" pour un toit vu
            de côté.
        couleurs : mur, toit et volets, déjà éclairés.
        """

        teinte_mur, teinte_toit, teinte_volets = couleurs
        l, h = mur.width(), mur.height()
        haut_toit = l * (0.62 if genre == "pignon" else 0.36)
        sommet = QPointF(mur.center().x(), mur.top() - haut_toit)
        painter.setPen(Qt.PenStyle.NoPen)

        # Cheminée, derrière le toit
        cheminee = QRectF(
            mur.left() + l * 0.68, mur.top() - haut_toit * 0.98, l * 0.11, haut_toit
        )
        painter.setBrush(eclairer("#B5705A"))
        painter.drawRect(cheminee)
        painter.setBrush(eclairer("#7D4637"))
        painter.drawRect(
            cheminee.adjusted(-l * 0.02, 0, l * 0.02, -cheminee.height() * 0.84)
        )

        # Mur, plus sombre du côté opposé au soleil
        facade = QLinearGradient(mur.left(), 0, mur.right(), 0)
        facade.setColorAt(0.0, melanger(teinte_mur, eclairer("#FFFFFF"), 0.25))
        facade.setColorAt(1.0, melanger(teinte_mur, eclairer("#5B6E8C"), 0.24))
        painter.setBrush(facade)
        if genre == "pignon":
            painter.drawPolygon(
                QPolygonF(
                    [
                        mur.bottomLeft(),
                        mur.topLeft(),
                        sommet,
                        mur.topRight(),
                        mur.bottomRight(),
                    ]
                )
            )
        else:
            painter.drawRect(mur)

        # Toit
        bord = l * 0.07
        clair = melanger(teinte_toit, eclairer("#FFFFFF"), 0.22)
        sombre = melanger(teinte_toit, eclairer("#2A1A24"), 0.26)
        if genre == "pignon":
            painter.setPen(crayon(clair, l * 0.115))
            painter.drawLine(mur.topLeft() + QPointF(-bord, bord * 0.6), sommet)
            painter.setPen(crayon(sombre, l * 0.115))
            painter.drawLine(sommet, mur.topRight() + QPointF(bord, bord * 0.6))
            painter.setPen(Qt.PenStyle.NoPen)
        else:
            tuiles = QLinearGradient(0, sommet.y(), 0, mur.top())
            tuiles.setColorAt(0.0, clair)
            tuiles.setColorAt(1.0, melanger(teinte_toit, sombre, 0.4))
            painter.setBrush(tuiles)
            pan = QPolygonF(
                [
                    mur.topLeft() + QPointF(-bord, l * 0.03),
                    QPointF(mur.left() + l * 0.06, sommet.y()),
                    QPointF(mur.right() - l * 0.06, sommet.y()),
                    mur.topRight() + QPointF(bord, l * 0.03),
                ]
            )
            painter.drawPolygon(pan)
            painter.setBrush(avec_alpha(sombre, 130))
            for t in (0.36, 0.70):
                y = sommet.y() + (mur.top() - sommet.y()) * t
                painter.drawRect(QRectF(mur.left(), y, l, max(0.4, l * 0.018)))

        # Ombre du toit sur le mur
        painter.setBrush(avec_alpha("#20304A", 50))
        painter.drawRect(QRectF(mur.left(), mur.top(), l, h * 0.09))

        lumiere = nuit if allumee else 0.0
        fl = l * (0.15 if genre == "pignon" else 0.105)
        fh = fl * 1.45
        porte = QRectF(0, 0, fl * 1.10, h * 0.46)
        if genre == "pignon":
            rangs = [mur.top() + h * 0.10, mur.top() + h * 0.54]
            fenetres = [(0.26, rangs[0]), (0.74, rangs[0]), (0.74, rangs[1])]
            porte.moveBottomLeft(QPointF(mur.left() + l * 0.18, mur.bottom()))
        else:
            y = mur.top() + h * 0.26
            fenetres = [(0.17, y), (0.83, y), (0.61, y)]
            porte.moveBottomLeft(QPointF(mur.left() + l * 0.33, mur.bottom()))

        for k, (t, y) in enumerate(fenetres):
            zone = QRectF(mur.left() + l * t - fl / 2, y, fl, min(fh, h * 0.42))
            self._dessiner_fenetre(
                painter, zone, teinte_volets, lumiere if k != 1 else 0.0, eclairer
            )
        if genre == "pignon":
            painter.setBrush(eclairer("#55758F"))
            painter.drawEllipse(
                QPointF(sommet.x(), mur.top() - haut_toit * 0.34), l * 0.06, l * 0.06
            )
        painter.setBrush(eclairer("#7A4A32"))
        painter.drawRoundedRect(porte, porte.width() * 0.3, porte.width() * 0.3)
        painter.setBrush(eclairer("#C9D3DC"))
        painter.drawRect(
            QRectF(
                porte.left() - fl * 0.2,
                mur.bottom() - h * 0.035,
                porte.width() + fl * 0.4,
                h * 0.05,
            )
        )

    def _dessiner_eglise(
        self,
        painter: QPainter,
        pied: QPointF,
        cote: float,
        nuit: float,
        eclairer: Lumiere,
    ) -> None:
        """Dessine l'église du village et son clocher bleu."""

        painter.setPen(Qt.PenStyle.NoPen)
        nef = QRectF(pied.x(), pied.y() - cote * 0.048, cote * 0.062, cote * 0.048)
        painter.setBrush(eclairer("#E6E9EE"))
        painter.drawRect(nef)
        painter.setBrush(eclairer("#46627F"))
        painter.drawPolygon(
            QPolygonF(
                [
                    nef.topLeft(),
                    nef.topLeft() - QPointF(0, cote * 0.030),
                    nef.topRight() - QPointF(cote * 0.008, cote * 0.030),
                    nef.topRight() + QPointF(cote * 0.004, 0),
                ]
            )
        )

        tour = QRectF(
            pied.x() - cote * 0.030, pied.y() - cote * 0.092, cote * 0.034, cote * 0.092
        )
        pierre = QLinearGradient(tour.left(), 0, tour.right(), 0)
        pierre.setColorAt(0.0, eclairer("#FFFFFF"))
        pierre.setColorAt(1.0, eclairer("#C6CFDA"))
        painter.setBrush(pierre)
        painter.drawRect(tour)
        fleche = QPolygonF(
            [
                tour.topLeft() - QPointF(cote * 0.004, 0),
                QPointF(tour.center().x(), tour.top() - cote * 0.052),
                tour.topRight() + QPointF(cote * 0.004, 0),
            ]
        )
        painter.setBrush(eclairer("#3F6E9A"))
        painter.drawPolygon(fleche)
        painter.setBrush(eclairer("#6C9CC4"))
        painter.drawPolygon(
            QPolygonF([fleche[0], fleche[1], QPointF(tour.center().x(), tour.top())])
        )
        painter.setPen(crayon(eclairer("#E2B04A"), cote * 0.0028))
        painter.drawLine(fleche[1], fleche[1] - QPointF(0, cote * 0.016))
        painter.drawLine(
            fleche[1] - QPointF(cote * 0.005, cote * 0.010),
            fleche[1] - QPointF(-cote * 0.005, cote * 0.010),
        )

        # Horloge, abat-son et vitraux
        horloge = QPointF(tour.center().x(), tour.top() + cote * 0.034)
        painter.setPen(crayon(eclairer("#3F5876"), cote * 0.0022))
        painter.setBrush(eclairer.toile("#FFFFFF"))
        painter.drawEllipse(horloge, cote * 0.0085, cote * 0.0085)
        painter.drawLine(horloge, horloge - QPointF(0, cote * 0.006))
        painter.drawLine(horloge, horloge + QPointF(cote * 0.004, 0))
        painter.setPen(Qt.PenStyle.NoPen)
        ouvertures = [
            QRectF(
                horloge.x() - cote * 0.005,
                tour.top() + cote * 0.007,
                cote * 0.010,
                cote * 0.014,
            )
        ]
        ouvertures += [
            QRectF(
                nef.left() + cote * x,
                nef.top() + cote * 0.012,
                cote * 0.007,
                cote * 0.020,
            )
            for x in (0.012, 0.028, 0.044)
        ]
        for k, zone in enumerate(ouvertures):
            for couleur in (
                eclairer("#55758F"),
                avec_alpha("#FFD27A", round((235 if k else 120) * nuit)),
            ):
                painter.setBrush(couleur)
                painter.drawRoundedRect(zone, cote * 0.0035, cote * 0.0035)
        porte = QRectF(
            horloge.x() - cote * 0.006,
            tour.bottom() - cote * 0.021,
            cote * 0.012,
            cote * 0.021,
        )
        painter.setBrush(eclairer("#7A4A32"))
        painter.drawRoundedRect(porte, cote * 0.005, cote * 0.005)

    # 2.3 -- Phare -------------------------------------------------------------

    def _dessiner_rocher(
        self, painter: QPainter, rect: QRectF, eclairer: Lumiere
    ) -> None:
        """Dessine le rocher du phare, ses facettes, son herbe et son escalier."""

        cote, horizon = self.taille(rect), self.ligne(rect)
        pied = self._pied_phare(rect)

        def p(x: float, y: float) -> QPointF:
            return QPointF(pied.x() + cote * x, horizon - cote * y)

        contour = [
            (-0.150, -0.008),
            (-0.128, 0.012),
            (-0.098, 0.018),
            (-0.078, 0.034),
            (-0.046, 0.041),
            (0.090, 0.041),
            (0.112, 0.028),
            (0.142, 0.020),
            (0.160, 0.008),
            (0.186, -0.008),
        ]
        roche = QLinearGradient(p(-0.15, 0), p(0.19, 0))
        roche.setColorAt(0.0, eclairer("#A9B6C2"))
        roche.setColorAt(1.0, eclairer("#5F7186"))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(roche)
        painter.drawPolygon(QPolygonF([p(*c) for c in contour]))

        for facette, couleur, alpha in (
            (
                ((-0.098, 0.018), (-0.078, 0.034), (-0.046, 0.041), (-0.060, 0.010)),
                "#D3DCE4",
                150,
            ),
            (
                ((-0.060, 0.010), (-0.046, 0.041), (-0.006, 0.040), (-0.020, 0.006)),
                "#7E90A3",
                140,
            ),
            (
                ((0.030, 0.004), (0.050, 0.038), (0.090, 0.041), (0.078, 0.008)),
                "#8C9DAF",
                150,
            ),
            (
                ((0.078, 0.008), (0.090, 0.041), (0.112, 0.028), (0.124, 0.002)),
                "#4E6076",
                170,
            ),
            (
                ((-0.128, 0.012), (-0.098, 0.018), (-0.106, -0.006), (-0.140, -0.006)),
                "#C2CDD7",
                130,
            ),
        ):
            painter.setBrush(avec_alpha(eclairer(couleur), alpha))
            painter.drawPolygon(QPolygonF([p(*c) for c in facette]))

        # Herbe au sommet
        herbe = QPainterPath(p(-0.080, 0.032))
        herbe.quadTo(p(-0.050, 0.050), p(0.000, 0.046))
        herbe.quadTo(p(0.070, 0.050), p(0.116, 0.027))
        herbe.quadTo(p(0.080, 0.036), p(0.040, 0.035))
        herbe.quadTo(p(-0.030, 0.034), p(-0.080, 0.032))
        painter.setBrush(eclairer("#5E9C6C"))
        painter.drawPath(herbe)

        # Escalier taillé dans la roche, de l'eau jusqu'au phare
        painter.setPen(crayon(eclairer("#EAF0F5"), cote * 0.0038))
        for k in range(6):
            t = k / 5
            x, y = 0.034 - 0.022 * t, 0.002 + 0.036 * t
            painter.drawLine(p(x - 0.009, y), p(x + 0.009, y))

    def _dessiner_maison_gardien(
        self, painter: QPainter, rect: QRectF, nuit: float, eclairer: Lumiere
    ) -> None:
        """Dessine la maisonnette du gardien, blottie contre le phare."""

        cote, pied = self.taille(rect), self._pied_phare(rect)
        l, h = cote * 0.056, cote * 0.032
        self._dessiner_maison(
            painter,
            QRectF(pied.x() + cote * 0.026, pied.y() - h, l, h),
            "long",
            (eclairer("#FFFFFF"), eclairer("#C9604A"), eclairer("#2F6CA8")),
            nuit,
            eclairer,
        )

    @staticmethod
    def _dessiner_phare(painter: QPainter, nuit: float, eclairer: Lumiere) -> None:
        """Dessine le phare dans un repère où sa hauteur vaut 1."""

        def demi(y: float) -> float:
            """Demi-largeur de la tour, plus étroite en haut."""

            return 0.082 + 0.062 * (1 - min(1.0, -y / 0.70)) ** 1.35

        painter.setPen(Qt.PenStyle.NoPen)

        # Tour, un peu évasée, et bandes qui suivent sa rondeur
        n = 14
        niveaux = [-0.70 * k / n for k in range(n + 1)]
        tour = QPainterPath(QPointF(-demi(0), 0))
        for y in niveaux[1:]:
            tour.lineTo(-demi(y), y)
        for y in reversed(niveaux):
            tour.lineTo(demi(y), y)
        tour.quadTo(0, 0.035, -demi(0), 0)
        painter.setBrush(eclairer("#FFFFFF"))
        painter.drawPath(tour)
        painter.save()
        painter.setClipPath(tour, Qt.ClipOperation.IntersectClip)
        painter.setBrush(eclairer("#2F6CA8"))
        for haut, bas in ((-0.655, -0.520), (-0.385, -0.245), (-0.105, 0.05)):
            bande = QPainterPath(QPointF(-0.2, haut))
            bande.quadTo(0, haut + 0.045, 0.2, haut)
            bande.lineTo(0.2, bas)
            bande.quadTo(0, bas + 0.045, -0.2, bas)
            bande.closeSubpath()
            painter.drawPath(bande)
        volume = QLinearGradient(-0.14, 0, 0.14, 0)
        volume.setColorAt(0.0, avec_alpha("#FFFFFF", 40))
        volume.setColorAt(0.35, avec_alpha("#FFFFFF", 0))
        volume.setColorAt(1.0, avec_alpha("#0E2444", 115))
        painter.setBrush(volume)
        painter.drawRect(QRectF(-0.2, -0.72, 0.4, 0.80))
        painter.restore()

        # Fenêtres et porte
        for x, y in ((-0.010, -0.460), (0.014, -0.200)):
            zone = QRectF(x - 0.018, y - 0.030, 0.036, 0.060)
            for couleur in (
                eclairer("#33506E"),
                avec_alpha("#FFD27A", round(255 * nuit)),
            ):
                painter.setBrush(couleur)
                painter.drawRoundedRect(zone, 0.017, 0.017)
        painter.setBrush(eclairer("#FFFFFF"))
        painter.drawRoundedRect(QRectF(-0.050, -0.098, 0.088, 0.112), 0.040, 0.040)
        painter.setBrush(eclairer("#B5432F"))
        painter.drawRoundedRect(QRectF(-0.038, -0.084, 0.064, 0.098), 0.030, 0.030)

        # Encorbellement et galerie, avec sa rambarde
        painter.setBrush(eclairer("#E4EAF1"))
        painter.drawPolygon(
            QPolygonF(
                [
                    QPointF(-0.082, -0.690),
                    QPointF(-0.128, -0.735),
                    QPointF(0.128, -0.735),
                    QPointF(0.082, -0.690),
                ]
            )
        )
        painter.setBrush(eclairer("#28435F"))
        painter.drawRoundedRect(QRectF(-0.142, -0.752, 0.284, 0.024), 0.008, 0.008)

        # Lanterne vitrée
        verre = QRectF(-0.066, -0.905, 0.132, 0.155)
        painter.setBrush(eclairer("#BFE0F0"))
        painter.drawRect(verre)
        painter.setBrush(avec_alpha("#FFE9A8", round(150 + 105 * nuit)))
        painter.drawRect(verre)
        painter.setBrush(avec_alpha("#FFF7DC", round(200 + 55 * nuit)))
        painter.drawEllipse(QPointF(0, -0.830), 0.030, 0.045)
        painter.setPen(crayon(eclairer("#28435F"), 0.009))
        for x in (-0.066, -0.026, 0.026, 0.066):
            painter.drawLine(QPointF(x, -0.905), QPointF(x, -0.750))
        painter.setPen(crayon(eclairer("#28435F"), 0.008))
        painter.drawLine(QPointF(-0.138, -0.808), QPointF(0.138, -0.808))
        for k in range(8):
            x = -0.136 + 0.272 * k / 7
            painter.drawLine(QPointF(x, -0.808), QPointF(x, -0.750))

        # Coupole, boule et paratonnerre
        painter.setPen(Qt.PenStyle.NoPen)
        coupole = QPainterPath(QPointF(-0.090, -0.900))
        coupole.cubicTo(-0.078, -0.975, -0.036, -1.000, 0, -1.005)
        coupole.cubicTo(0.036, -1.000, 0.078, -0.975, 0.090, -0.900)
        coupole.closeSubpath()
        rouge = QLinearGradient(-0.09, 0, 0.09, 0)
        rouge.setColorAt(0.0, eclairer("#F0785C"))
        rouge.setColorAt(1.0, eclairer("#A93422"))
        painter.setBrush(rouge)
        painter.drawPath(coupole)
        painter.setBrush(eclairer("#28435F"))
        painter.drawRect(QRectF(-0.096, -0.912, 0.192, 0.018))
        painter.drawEllipse(QPointF(0, -1.012), 0.016, 0.016)
        painter.setPen(crayon(eclairer("#28435F"), 0.007))
        painter.drawLine(QPointF(0, -1.02), QPointF(0, -1.085))

    # 2.4 -- Rendu animé -------------------------------------------------------

    def dessiner_fumees(self, painter: QPainter, rect: QRectF, palette: dict) -> None:
        """Dessine la fumée de deux cheminées, qui monte et se dissipe."""

        cote, horizon = self.taille(rect), self.ligne(rect)
        teinte = melanger(palette["nuage"], "#8FA0B4", 0.35 * (1 - palette["nuit"]))
        painter.setPen(Qt.PenStyle.NoPen)

        for numero in FUMEES:
            x, l, h, *_ = MAISONS[numero]
            bouche = QPointF(
                rect.left() + rect.width() * x + cote * l * 0.235,
                horizon - cote * (0.007 + h + l * 0.36),
            )
            for k in range(6):
                t = (self._temps / 9.0 + k / 6 + numero * 0.13) % 1.0
                # Elle naît transparente, s'élargit et s'efface
                alpha = 150 * min(1.0, t * 6) * (1 - t) ** 1.4
                vent = 0.055 * t**1.5 + 0.006 * math.sin(t * 9 + self._temps * 0.4)
                r = cote * (0.0045 + 0.0135 * t)
                painter.setBrush(avec_alpha(teinte, round(alpha)))
                painter.drawEllipse(
                    bouche + QPointF(cote * vent, -cote * 0.085 * t), r, r * 0.85
                )

    def dessiner_faisceaux(
        self, painter: QPainter, rect: QRectF, palette: dict
    ) -> None:
        """La nuit, dessine les deux faisceaux opposés du phare, qui tourne."""

        nuit = palette["nuit"]
        if nuit < 0.02:
            return

        cote = self.taille(rect)
        lampe = self.lampe_phare(rect)
        angle = self._temps * math.tau / self.TOUR_PHARE_S

        painter.save()
        painter.setClipRect(
            QRectF(
                rect.left(), rect.top(), rect.width(), rect.height() * self._horizon
            ),
            Qt.ClipOperation.IntersectClip,
        )
        painter.setPen(Qt.PenStyle.NoPen)
        for demi_tour in (0.0, math.pi):
            # Vu de côté, un faisceau qui tourne s'allonge puis se raccourcit ;
            # il s'élargit quand il vient vers nous
            travers = math.cos(angle + demi_tour)
            face = math.sin(angle + demi_tour)
            bout = lampe.x() + rect.width() * 0.95 * travers
            ouverture = cote * (0.035 + 0.055 * (1 + face))
            force = nuit * abs(travers) ** 0.7
            clarte = QLinearGradient(lampe.x(), 0, bout, 0)
            clarte.setColorAt(0.0, avec_alpha("#FFEDB8", round(160 * force)))
            clarte.setColorAt(0.35, avec_alpha("#FFE7A6", round(58 * force)))
            clarte.setColorAt(1.0, avec_alpha("#FFE7A6", 0))
            painter.setBrush(clarte)
            painter.drawPolygon(
                QPolygonF(
                    [
                        lampe - QPointF(0, cote * 0.006),
                        QPointF(bout, lampe.y() - ouverture),
                        QPointF(bout, lampe.y() + ouverture),
                        lampe + QPointF(0, cote * 0.006),
                    ]
                )
            )

        # Le halo grandit doucement quand un faisceau passe face à nous
        eclat = abs(math.sin(angle)) ** 5
        rayon = cote * (0.060 + 0.060 * eclat)
        halo = QRadialGradient(lampe, rayon)
        halo.setColorAt(0.0, avec_alpha("#FFF6D8", round(245 * nuit)))
        halo.setColorAt(0.30, avec_alpha("#FFE7A6", round((110 + 70 * eclat) * nuit)))
        halo.setColorAt(1.0, avec_alpha("#FFE7A6", 0))
        painter.setBrush(halo)
        painter.drawEllipse(lampe, rayon, rayon)
        painter.restore()
