################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_6/onglet_4_6_3                   #
# Onglet 4.6.3.7 – Paysage de l'automne                                        #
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


# 1 -- Automne -----------------------------------------------------------------


class Automne(Paysage):
    """Château, forêt rousse, vignes, épouvantail et champignons."""

    CIEL = ("#86AEE0", "#FFDCC2")
    SOL = ("#D3A254", "#9A6E36")

    # Feuillages, de l'ombre à la lumière
    ESSENCES = (
        ("#9A3D26", "#B4492B", "#C45935"),
        ("#A55F22", "#C2782E", "#D08B3A"),
        ("#A98134", "#C59A3E", "#D3AE52"),
        ("#66713A", "#7A8542", "#8C9650"),
        ("#84422A", "#9C502E", "#AE6038"),
    )

    # 1.1 -- Fond --------------------------------------------------------------

    def _fond(self) -> None:
        """Dessine les lointains de l'automne."""

        self._nuage(0.26, 0.23, 0.085)
        self._nuage(0.86, 0.29, 0.065)
        self._oiseaux()

        self._colline(
            [(-0.30, 0.52), (-0.10, 0.465), (0.22, 0.510), (0.50, 0.445)]
            + [(0.80, 0.505), (1.15, 0.46)],
            "#B49AB4",
            "#CFAFA8",
        )
        self._colline(
            [(-0.30, 0.530), (0.0, 0.550), (0.34, 0.532), (0.70, 0.512), (1.15, 0.545)],
            "#C98A56",
            "#B8743E",
        )
        self._chateau(0.700, 0.528, 0.105)
        self._foret()

        # Brume qui s'attarde au pied de la forêt
        for s, v, rx in ((0.02, 0.640, 0.15), (0.45, 0.632, 0.13), (0.90, 0.642, 0.16)):
            for part in (1.0, 0.72, 0.44):
                self._pois(
                    s,
                    v,
                    rx * part,
                    0.011 * part,
                    avec_alpha(self.lumiere("#FFF1E2"), 26),
                )

        self._vigne()
        self._sol(
            [(-0.30, 0.738), (0.0, 0.752), (0.30, 0.738), (0.68, 0.756), (1.15, 0.740)]
        )
        self._epouvantail(0.700, 0.812, 0.112)
        self._panier(0.105, 0.822, 0.050)
        self._barriere(0.90, 1.12, 0.776, 0.036, "#9A6E48", neige=False)

        for _ in range(22):
            self._touffe(
                *self._semer(0.765, 0.0, 0.002),
                self.hasard.uniform(0.013, 0.020),
                "#8A6A2E",
                "#C99A44",
                "#A9803A",
                brins=4,
            )
        self._fleurs(110, ("#D9562B", "#F0A03C", "#B5421F", "#F5C95A"), 0.0052)
        for s, v, taille in (
            (0.380, 0.806, 0.0165),
            (0.425, 0.800, 0.0215),
            (0.472, 0.810, 0.0140),
        ):
            self._citrouille(s, v, taille)

    def _oiseaux(self) -> None:
        """Oiseaux migrateurs, en V."""

        tete = self._place_dans_le_ciel(0.10, haut=0.135, bas=0.428)
        tete += QPointF(self.h * 0.050, 0)
        self.painter.setBrush(Qt.BrushStyle.NoBrush)
        self.painter.setPen(crayon(self.lumiere("#4A5068"), self.h * 0.0038))
        for i in range(-4, 5):
            p = tete + QPointF(-0.026 * abs(i), 0.0165 * i - 0.003 * abs(i)) * self.h
            aile = self.h * 0.0095
            vol = QPainterPath(p + QPointF(-aile * 0.9, -aile * 0.75))
            vol.quadTo(p + QPointF(-aile * 0.35, -aile * 0.75), p)
            vol.quadTo(
                p + QPointF(aile * 0.35, -aile * 0.75), p + QPointF(aile, -aile * 0.6)
            )
            self.painter.drawPath(vol)

    def _chateau(self, s: float, v: float, taille: float) -> None:
        """Petit château aux toits d'ardoise."""

        with self._repere(s, v, taille):
            self._forme(
                "#E9DCC8", (-0.40, 0.06), (0.40, 0.06), (0.40, -0.34), (-0.40, -0.34)
            )
            self._forme(
                "#6E7C9A", (-0.42, -0.33), (0.42, -0.33), (0.32, -0.54), (-0.32, -0.54)
            )
            for x, large, haut in (
                (-0.44, 0.105, 0.52),
                (0.44, 0.105, 0.52),
                (0.0, 0.125, 0.66),
            ):
                self._forme(
                    "#F4EADA",
                    (x - large, 0.06),
                    (x + large * 0.3, 0.06),
                    (x + large * 0.3, -haut),
                    (x - large, -haut),
                )
                self._forme(
                    "#CDBCA4",
                    (x + large * 0.3, 0.06),
                    (x + large, 0.06),
                    (x + large, -haut),
                    (x + large * 0.3, -haut),
                )
                self._forme(
                    "#7E8DAC",
                    (x - large * 1.3, -haut),
                    (x, -haut - 0.40),
                    (x + large * 1.3, -haut),
                )
                self._forme(
                    "#5B6885",
                    (x + large * 0.2, -haut),
                    (x, -haut - 0.40),
                    (x + large * 1.3, -haut),
                )
                self._ovale(x - 0.015, -haut + 0.14, 0.032, 0.050, self._vitre())
            for x in (-0.24, 0.24):
                self._ovale(x, -0.16, 0.034, 0.052, self._vitre())
            self._trait("#5B6885", 0.016, (0, -1.06), (0, -1.20))
            self._forme("#D8443C", (0, -1.20), (0.16, -1.155), (0, -1.11))

    def _foret(self) -> None:
        """Forêt rousse, du fond vers l'avant."""

        arbres = sorted(
            (self.hasard.random() ** 0.8, self._au_hasard()) for _ in range(165)
        )
        for profondeur, s in arbres:
            crete = 0.552 + 0.012 * math.sin(s * 7)
            self._arbrisseau(
                s,
                crete + 0.078 * profondeur,
                (0.0115 + 0.0070 * profondeur) * self.hasard.uniform(0.85, 1.15),
                *self.hasard.choices(self.ESSENCES, (4, 4, 3, 1, 3))[0],
            )

    def _vigne(self) -> None:
        """Vigne en rangs sur le coteau, avec ses piquets."""

        self._colline(
            [(-0.30, 0.645), (0.0, 0.660), (0.30, 0.642), (0.70, 0.668), (1.15, 0.640)],
            "#C9A15C",
            "#B98B45",
        )
        feuillages = ("#A8442A", "#C97A2E", "#94822F", "#B85A2C")
        for rang, v in enumerate((0.672, 0.694, 0.722)):
            ampleur = 0.78 + 0.26 * rang

            def hauteur(s: float) -> float:
                return v + 0.010 * math.sin(s * 5.2 + 0.4)

            # Terre à l'ombre, cep et piquets, puis feuillage et grappes
            abscisses = [self.DEBUT + 0.08 * k for k in range(18)]
            self._ligne(
                avec_alpha(self.lumiere("#6E4A24"), 120),
                0.0052 * ampleur,
                *((s, hauteur(s) + 0.0125 * ampleur) for s in abscisses),
            )
            for s in abscisses:
                pied = self._point(s, hauteur(s) + 0.012 * ampleur)
                self.painter.setPen(
                    crayon(self.lumiere("#7A5638"), self.h * 0.0034 * ampleur)
                )
                self.painter.drawLine(pied, pied - QPointF(0, self.h * 0.026 * ampleur))
            n = 58 - 8 * rang
            for k in range(n):
                s = self.DEBUT + (self.FIN - self.DEBUT) * k / (n - 1)
                y = hauteur(s) + self.hasard.uniform(-0.0014, 0.0014)
                couleur = self.hasard.choice(feuillages)
                self._pois(
                    s, y, 0.0092 * ampleur, 0.0068 * ampleur, self.lumiere(couleur)
                )
                self._pois(
                    s - 0.006,
                    y - 0.0024 * ampleur,
                    0.0056 * ampleur,
                    0.0032 * ampleur,
                    self.lumiere(melanger(couleur, "#FFCB7A", 0.38)),
                )
                if k % 5 == 2:
                    self._pois(
                        s + 0.008,
                        y + 0.0052 * ampleur,
                        0.0030 * ampleur,
                        0.0040 * ampleur,
                        self.lumiere("#5B3A78"),
                    )

    def _epouvantail(self, s: float, v: float, taille: float) -> None:
        """Épouvantail aux bras de paille, avec un corbeau peu impressionné."""

        with self._repere(s, v, taille):
            self._trait("#7A5638", 0.036, (0, 0), (0, -0.66))
            self._trait("#7A5638", 0.032, (-0.40, -0.55), (0.40, -0.57))
            for x, sens in ((-0.40, -1), (0.40, 1)):
                for k in (-1, 0, 1):
                    self._trait(
                        "#EBC868",
                        0.018,
                        (x, -0.56),
                        (x + 0.09 * sens, -0.56 + 0.045 * k),
                    )
            self._forme(
                "#3F6FA8",
                (-0.35, -0.62),
                (0.35, -0.62),
                (0.35, -0.50),
                (0.13, -0.49),
                (0.16, -0.22),
                (-0.16, -0.22),
                (-0.13, -0.49),
                (-0.35, -0.50),
            )
            self._forme(
                "#345C8C",
                (0.03, -0.62),
                (0.35, -0.62),
                (0.35, -0.50),
                (0.13, -0.49),
                (0.16, -0.22),
                (0.05, -0.22),
            )
            self._forme(
                "#E9B44C",
                (-0.10, -0.36),
                (-0.02, -0.36),
                (-0.02, -0.27),
                (-0.10, -0.27),
            )
            for x in (-0.13, -0.05, 0.03, 0.11):
                self._trait("#EBC868", 0.018, (x, -0.22), (x - 0.01, -0.15))
            self._trait("#D8362F", 0.050, (-0.09, -0.63), (0.09, -0.63))
            self._ovale(0, -0.735, 0.105, 0.110, "#EBC98E")
            for x in (-0.038, 0.038):
                self._ovale(x, -0.745, 0.014, 0.016, "#3A2A20")
            self._trait(
                "#8A4A2A", 0.012, (-0.045, -0.695), (0.0, -0.680), (0.045, -0.695)
            )
            self._ovale(0, -0.815, 0.200, 0.038, "#8E6532")
            self._forme(
                "#A97A3E", (-0.10, -0.82), (0.10, -0.82), (0.05, -0.98), (-0.07, -0.96)
            )
            self._trait("#D8362F", 0.024, (-0.095, -0.845), (0.095, -0.845))
            # Corbeau posé sur le bras
            self._souple(
                "#2B2E3E", (0.17, -0.60), (0.24, -0.70), (0.35, -0.68), (0.30, -0.59)
            )
            self._ovale(0.335, -0.715, 0.040, 0.038, "#2B2E3E")
            self._forme("#E9A03C", (0.365, -0.730), (0.425, -0.710), (0.365, -0.700))

    def _panier(self, s: float, v: float, taille: float) -> None:
        """Panier d'osier rempli de pommes."""

        with self._repere(s, v, taille):
            self._trait("#8A5E36", 0.060, (-0.42, -0.42), (0.0, -1.05), (0.42, -0.42))
            for x, y, couleur in (
                (-0.26, -0.50, "#D8362F"),
                (0.02, -0.54, "#E8583A"),
                (0.28, -0.50, "#C92A2A"),
                (-0.12, -0.62, "#E8583A"),
                (0.15, -0.64, "#D8362F"),
            ):
                self._ovale(x, y, 0.150, 0.145, couleur)
                self._ovale(x - 0.05, y - 0.05, 0.040, 0.036, "#FFD9C8")
            self._forme(
                "#8A5526", (-0.50, -0.46), (0.50, -0.46), (0.38, 0.02), (-0.38, 0.02)
            )
            for y in (-0.34, -0.20, -0.07):
                self._trait("#D9A866", 0.050, (-0.44 - y * 0.1, y), (0.44 + y * 0.1, y))
            self._trait("#EBC28A", 0.085, (-0.50, -0.46), (0.50, -0.46))

    def _citrouille(self, s: float, v: float, taille: float) -> None:
        """Citrouille côtelée."""

        with self._repere(s, v, taille):
            self.painter.setBrush(avec_alpha("#4A2A10", 70))
            self.painter.drawEllipse(QPointF(0.2, 0.62), 1.2, 0.20)
            for x, large, couleur in (
                (-0.62, 0.48, "#C9560F"),
                (0.62, 0.48, "#B04A10"),
                (-0.30, 0.50, "#E8741E"),
                (0.32, 0.50, "#D8641C"),
                (0.0, 0.42, "#F8953A"),
            ):
                self._ovale(x, 0.0, large, 0.72, couleur)
            self._trait("#5F7A34", 0.24, (0.0, -0.66), (0.10, -0.92), (0.30, -1.02))

    # 1.2 -- Premier plan ------------------------------------------------------

    def _premier_plan(self) -> None:
        """Fougères rousses, champignons et feuilles mortes."""

        for i in range(22):
            s = self.DEBUT + (self.FIN - self.DEBUT) * (i + self.hasard.random()) / 22
            self._touffe(
                s,
                1.004,
                self.hasard.uniform(0.030, 0.056),
                "#7A4A1E",
                "#B0702A",
                "#D99A44",
            )
        for _ in range(46):
            self._pois(
                self._entiere(self._au_hasard(), 0.0066),
                self.hasard.uniform(0.945, 0.995),
                0.0066,
                0.0042,
                self.lumiere(
                    self.hasard.choice(("#D9562B", "#F0A03C", "#B5421F", "#F5C95A"))
                ),
            )
        for s, taille in (
            (0.105, 0.060),
            (0.175, 0.040),
            (0.44, 0.052),
            (0.500, 0.036),
            (0.86, 0.058),
            (-0.14, 0.046),
        ):
            self._champignon(s, taille)

    def _champignon(self, s: float, taille: float) -> None:
        """Amanite rouge à pois blancs."""

        with self._repere(self._entiere(s, taille * 0.48), 0.992, taille):
            self._souple(
                "#FFF6E8", (-0.13, 0.0), (-0.09, -0.52), (0.09, -0.52), (0.14, 0.0)
            )
            self._souple(
                "#DCCBB4", (0.03, 0.0), (0.04, -0.50), (0.09, -0.50), (0.14, 0.0)
            )
            chapeau = QPainterPath(QPointF(-0.46, -0.48))
            chapeau.cubicTo(-0.42, -1.12, 0.42, -1.12, 0.46, -0.48)
            chapeau.quadTo(0.0, -0.36, -0.46, -0.48)
            self.painter.fillPath(chapeau, self.lumiere("#D42F2A"))
            self._trait(
                "#F2E2CC", 0.045, (-0.40, -0.475), (0.0, -0.405), (0.40, -0.475)
            )
            for x, y, r in (
                (-0.20, -0.72, 0.072),
                (0.08, -0.84, 0.082),
                (0.27, -0.64, 0.060),
                (-0.02, -0.58, 0.050),
            ):
                self._ovale(x, y, r, r * 0.80, "#FFFFFF")
