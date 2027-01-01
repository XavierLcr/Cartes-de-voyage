################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_6/onglet_4_6_3                   #
# Onglet 4.6.3.5 – Paysage du printemps                                        #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import math

from PyQt6.QtCore import QPointF, Qt
from PyQt6.QtGui import QPainterPath

from _0_Utilitaires._0_02_couleurs import avec_alpha, melanger
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_3.onglet_4_6_3_03_paysage import (
    Paysage,
)
from _4_Interface._4_3_Dessins._4_3_0_outils import crayon


# 1 -- Printemps ---------------------------------------------------------------


class Printemps(Paysage):
    """Village, verger en fleurs, mare et champs de tulipes sous l'arc-en-ciel."""

    CIEL = ("#8FD0F2", "#EAF8F4")
    SOL = ("#9CD465", "#5FA544")

    # 1.1 -- Fond --------------------------------------------------------------

    def _fond(self) -> None:
        """Dessine les lointains du printemps."""

        self._nuage(0.62, 0.15, 0.095)
        self._nuage(0.22, 0.31, 0.060)
        self._arc_en_ciel()
        for s, v, taille in (
            (0.30, 0.215, 0.030),
            (0.42, 0.250, 0.024),
            (0.20, 0.262, 0.021),
        ):
            self._hirondelle(s, v, taille)

        self._colline(
            [(-0.30, 0.49), (-0.08, 0.525), (0.20, 0.455), (0.50, 0.515)]
            + [(0.82, 0.465), (1.15, 0.52)],
            "#A9D6BE",
            "#93CBA2",
        )
        self._bocage()
        self._colline(
            [(-0.30, 0.575), (-0.08, 0.560), (0.18, 0.578), (0.52, 0.535)]
            + [(0.80, 0.585), (1.15, 0.545)],
            "#8BCB74",
            "#74B862",
        )
        self._verger()
        self._village()

        self._sol(
            [
                (-0.30, 0.625),
                (-0.08, 0.650),
                (0.28, 0.628),
                (0.62, 0.665),
                (1.15, 0.632),
            ]
        )
        self._tulipes(0.64, 1.12)
        self._ruisseau()
        for s, v, sens in ((0.60, 0.722, 1), (0.685, 0.738, -1), (0.150, 0.712, 1)):
            self._mouton(s, v, sens)
        self._barriere(0.60, 1.12, 0.770, 0.036, "#B58A62", neige=False)

        for _ in range(26):
            self._touffe(
                *self._semer(0.70, 0.0, 0.002),
                self.hasard.uniform(0.012, 0.018),
                "#6FB24A",
                "#BCE486",
                brins=4,
            )
        self._fleurs(84, ("#FFFFFF", "#FFE266", "#F58FB4", "#FFFFFF", "#B79BEA"))

    def _arc_en_ciel(self) -> None:
        """Arc-en-ciel léger, comme après une giboulée."""

        self.painter.setBrush(Qt.BrushStyle.NoBrush)
        centre = self._point(0.86, 0.66)
        for i, couleur in enumerate(
            ("#F2787C", "#F8AE62", "#F8E27A", "#8FD88A", "#7DB9F0", "#A995E6")
        ):
            rayon = self.h * (0.335 - 0.0105 * i)
            alpha = round(120 * (1 - 0.85 * self.nuit))
            self.painter.setPen(crayon(avec_alpha(couleur, alpha), self.h * 0.0115))
            self.painter.drawEllipse(centre, rayon * 1.12, rayon)

    def _hirondelle(self, s: float, v: float, taille: float) -> None:
        """Hirondelle en vol, à la queue fourchue."""

        with self._repere(s, v, taille):
            self._souple(
                "#2F3B5E", (-0.10, 0.02), (0.18, -0.10), (0.42, -0.06), (0.10, 0.10)
            )
            self._forme("#2F3B5E", (0.06, -0.02), (-0.30, -0.62), (-0.02, 0.05))
            self._forme("#3C4A72", (0.14, 0.02), (0.02, 0.60), (0.24, 0.02))
            self._forme("#2F3B5E", (-0.06, 0.0), (-0.62, -0.06), (-0.06, 0.06))
            self._forme("#2F3B5E", (-0.06, 0.02), (-0.56, 0.18), (-0.04, 0.09))
            self._ovale(0.32, -0.02, 0.055, 0.035, "#D9603C")

    def _bocage(self) -> None:
        """Haies et champs clairs sur les collines du fond."""

        for s, v, rx, couleur in (
            (0.02, 0.535, 0.052, "#C3E08C"),
            (0.36, 0.515, 0.050, "#D8E48E"),
            (0.68, 0.512, 0.056, "#BEDD92"),
            (0.94, 0.505, 0.045, "#DDE59A"),
        ):
            self._pois(s, v, rx, 0.0105, avec_alpha(self.lumiere(couleur), 200))
        for i in range(34):
            s = self.DEBUT + (self.FIN - self.DEBUT) * i / 33
            v = 0.530 + 0.014 * math.sin(s * 9) + 0.010 * (i % 3)
            self._pois(s, v, 0.0062, 0.0058, self.lumiere("#5E9E6C"))
            self._pois(s - 0.004, v - 0.002, 0.0036, 0.0030, self.lumiere("#86BF7E"))

    def _verger(self) -> None:
        """Verger en fleurs, en rangs."""

        for rang in range(3):
            for i in range(9):
                s = 0.36 + (0.080 + 0.004 * rang) * i + 0.038 * (rang % 2)
                v = 0.565 + 0.027 * rang + 0.010 * math.sin(i * 0.8)
                pied = self._point(s, v + 0.006)
                self.painter.setPen(crayon(self.lumiere("#6E5146"), self.h * 0.0030))
                self.painter.drawLine(pied, pied + QPointF(0, self.h * 0.013))
                teintes = (
                    ("#D98FAE", "#F2B3CA", "#FFE3EC")
                    if (i + rang) % 3
                    else ("#CDB9C6", "#EFE2EA", "#FFFFFF")
                )
                self._arbrisseau(s, v, 0.0120 + 0.0014 * rang, *teintes)

    def _village(self) -> None:
        """Quelques maisons autour du clocher."""

        for s, v, taille, mur, toit in (
            (-0.13, 0.606, 0.034, "#F2DCC2", "#B85A44"),
            (0.215, 0.606, 0.032, "#FBEFE0", "#D07A5A"),
            (-0.03, 0.616, 0.040, "#F6E9D6", "#C9674C"),
            (0.165, 0.622, 0.038, "#F3E3CC", "#B85A44"),
        ):
            self._maison(s, v, taille, mur, toit, 0.75)
        with self._repere(0.070, 0.622, 0.125):
            self._forme("#EFE0CB", (-0.10, 0), (0.04, 0), (0.04, -0.62), (-0.10, -0.62))
            self._forme("#D2BFA8", (0.04, 0), (0.10, 0), (0.10, -0.62), (0.04, -0.62))
            self._forme("#7C8CA8", (-0.13, -0.60), (0.0, -1.08), (0.13, -0.60))
            self._forme("#5C6A88", (0.03, -0.60), (0.0, -1.08), (0.13, -0.60))
            self._trait("#C9A24A", 0.018, (0, -1.08), (0, -1.18))
            self._ovale(-0.02, -0.47, 0.040, 0.042, self._vitre())
        for s, v, taille in (
            (-0.085, 0.612, 0.014),
            (0.115, 0.618, 0.015),
            (0.250, 0.618, 0.013),
        ):
            self._arbrisseau(s, v, taille, "#3F7F3E", "#64A84E", "#9AD070")

    def _tulipes(self, debut: float, fin: float) -> None:
        """Champ de tulipes, en bandes de couleur."""

        couleurs = ("#E8485C", "#FFC93C", "#F78FB3", "#8E5BC0", "#FF8A47", "#FFFFFF")
        for i, couleur in enumerate(couleurs):
            v = 0.672 + 0.0088 * i
            bande = QPainterPath(self._point(debut + 0.010 * i, v))
            bande.quadTo(
                self._point((debut + fin) / 2, v + 0.012), self._point(fin, v - 0.006)
            )
            bande.lineTo(self._point(fin, v + 0.0005))
            bande.quadTo(
                self._point((debut + fin) / 2, v + 0.0185),
                self._point(debut + 0.010 * i, v + 0.0062),
            )
            self.painter.fillPath(bande, self.lumiere(couleur))
            for j in range(26):
                t = j / 25
                s = debut + 0.010 * i + (fin - debut - 0.010 * i) * t
                y = v + 0.0005 + 0.018 * t * (1 - t) - 0.006 * t * t
                clair = melanger(couleur, "#FFFFFF", 0.35)
                self._pois(s, y, 0.0022, 0.0026, self.lumiere(clair))

    def _ruisseau(self) -> None:
        """Ruisseau qui serpente jusqu'à une mare, sous un petit pont."""

        gauche = [(0.335, 0.655), (0.375, 0.675), (0.300, 0.700), (0.335, 0.735)]
        droite = [(0.395, 0.748), (0.355, 0.705), (0.425, 0.676), (0.352, 0.655)]
        for ecart, couleur in ((0.006, "#D9CFA0"), (0.0, "#6FBFE6")):
            forme = QPainterPath(self._point(gauche[0][0] - ecart, gauche[0][1]))
            for (s0, v0), (s1, v1) in zip(gauche, gauche[1:]):
                milieu = (v0 + v1) / 2
                forme.cubicTo(
                    self._point(s0 - ecart, milieu),
                    self._point(s1 - ecart, milieu),
                    self._point(s1 - ecart, v1),
                )
            forme.lineTo(self._point(droite[0][0] + ecart, droite[0][1]))
            for (s0, v0), (s1, v1) in zip(droite, droite[1:]):
                milieu = (v0 + v1) / 2
                forme.cubicTo(
                    self._point(s0 + ecart, milieu),
                    self._point(s1 + ecart, milieu),
                    self._point(s1 + ecart, v1),
                )
            forme.closeSubpath()
            self.painter.fillPath(forme, self.lumiere(couleur))

        with self._repere(0.400, 0.768, 0.10):
            self._ovale(0, 0.02, 0.62, 0.225, "#C8C48C")
            self._ovale(0, 0.00, 0.57, 0.190, "#5AAEDC")
            self._ovale(-0.08, -0.03, 0.40, 0.115, "#8ED0EE")
            self._trait("#E4F6FD", 0.020, (-0.30, -0.02), (-0.10, -0.04), (0.02, -0.02))
            self._trait("#E4F6FD", 0.016, (0.06, 0.08), (0.20, 0.06), (0.32, 0.075))
            for x, y in ((0.28, -0.03), (0.38, 0.04), (-0.34, 0.08)):
                self._ovale(x, y, 0.065, 0.028, "#4E9A4A")
                self._ovale(x, y - 0.022, 0.026, 0.020, "#FBD3E2")
            # Roseaux
            for x, haut in (
                (-0.56, 0.42),
                (-0.48, 0.54),
                (-0.41, 0.38),
                (0.52, 0.40),
                (0.58, 0.50),
            ):
                self._trait("#5C9440", 0.026, (x, 0.08), (x + 0.01, -haut))
                self._trait(
                    "#7A4E2C",
                    0.050,
                    (x + 0.01, -haut + 0.13),
                    (x + 0.012, -haut + 0.03),
                )

        # Pont de pierre
        with self._repere(0.352, 0.694, 0.052):
            pont = QPainterPath(QPointF(-0.62, 0.16))
            pont.quadTo(0.0, -0.52, 0.62, 0.16)
            pont.lineTo(0.40, 0.18)
            pont.quadTo(0.0, -0.26, -0.40, 0.18)
            pont.closeSubpath()
            self.painter.fillPath(pont, self.lumiere("#B9AE9C"))
            self._trait("#E0D7C6", 0.060, (-0.60, 0.13), (0.0, -0.195), (0.60, 0.13))

    def _mouton(self, s: float, v: float, sens: int) -> None:
        """Mouton qui broute."""

        with self._repere(s, v, 0.034, miroir=sens < 0):
            for x in (-0.24, 0.18):
                self._trait("#3B3A44", 0.10, (x, -0.10), (x, 0.20))
            for x, y, r, couleur in (
                (0.00, -0.14, 0.37, "#CDD4DF"),
                (-0.23, -0.27, 0.27, "#FFFFFF"),
                (0.03, -0.35, 0.29, "#FFFFFF"),
                (0.25, -0.24, 0.25, "#F4F6FA"),
                (-0.05, -0.15, 0.26, "#F4F6FA"),
            ):
                self._ovale(x, y, r, r * 0.92, couleur)
            self._ovale(0.48, -0.16, 0.175, 0.145, "#3B3A44")
            self._ovale(0.36, -0.25, 0.085, 0.045, "#3B3A44")

    # 1.2 -- Premier plan ------------------------------------------------------

    def _premier_plan(self) -> None:
        """Herbes hautes, tulipes et pâquerettes."""

        for i in range(24):
            s = self.DEBUT + (self.FIN - self.DEBUT) * (i + self.hasard.random()) / 24
            self._touffe(
                s,
                1.004,
                self.hasard.uniform(0.034, 0.062),
                "#3F8A34",
                "#66B048",
                "#97D266",
            )
        fleurs = ("#E8485C", "#FFC93C", "#F78FB3", "#B07BE0", "#FF8A47")
        for i in range(11):
            s = (
                self.DEBUT
                + (self.FIN - self.DEBUT) * (i + self.hasard.uniform(0.2, 0.8)) / 11
            )
            taille = self.hasard.uniform(0.062, 0.088)
            with self._repere(self._entiere(s, taille * 0.28), 1.004, taille):
                penche = self.hasard.uniform(-0.10, 0.10)
                self._trait(
                    "#4C9438", 0.050, (0, 0), (penche * 0.4, -0.40), (penche, -0.74)
                )
                if i % 3 == 2:
                    for k in range(8):
                        tour = math.tau * k / 8
                        self._ovale(
                            penche + 0.115 * math.cos(tour),
                            -0.80 + 0.100 * math.sin(tour),
                            0.062,
                            0.055,
                            "#FFFFFF",
                        )
                    self._ovale(penche, -0.80, 0.062, 0.056, "#FFC93C")
                    continue
                couleur = fleurs[i % 5]
                sombre = melanger(couleur, "#5A1030", 0.28).name()
                self._souple(
                    sombre,
                    (penche - 0.14, -0.96),
                    (penche - 0.13, -0.74),
                    (penche, -0.66),
                    (penche + 0.13, -0.74),
                    (penche + 0.14, -0.96),
                    (penche, -0.86),
                )
                self._ovale(penche, -0.82, 0.082, 0.150, couleur)
                self._ovale(
                    penche - 0.025,
                    -0.86,
                    0.030,
                    0.085,
                    melanger(couleur, "#FFFFFF", 0.45),
                )
