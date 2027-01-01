################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_6/onglet_4_6_3                   #
# Onglet 4.6.3.4 – Paysage de l'hiver                                          #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import math

from PyQt6.QtCore import QPointF, QRectF
from PyQt6.QtGui import QPainterPath

from _0_Utilitaires._0_02_couleurs import avec_alpha, melanger
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_3.onglet_4_6_3_03_paysage import (
    Paysage,
)


# 1 -- Hiver -------------------------------------------------------------------


class Hiver(Paysage):
    """Montagnes enneigées, lac gelé, chalets et bonhomme de neige."""

    CIEL = ("#8FB4DE", "#EDF3FB")
    SOL = ("#F6FAFF", "#CDDCF0")

    # 1.1 -- Fond --------------------------------------------------------------

    def _fond(self) -> None:
        """Dessine les lointains de l'hiver."""

        self._nuage(0.80, 0.21, 0.085)
        self._nuage(0.30, 0.30, 0.060)

        # Chaîne lointaine, noyée dans la brume, puis les grands sommets
        self._colline(
            [(-0.30, 0.46), (-0.12, 0.42), (0.10, 0.47), (0.32, 0.41), (0.52, 0.46)]
            + [(0.74, 0.40), (0.92, 0.45), (1.15, 0.41)],
            "#C3D3EA",
            "#DFE9F6",
        )
        for sommet in (
            (-0.16, 0.420, 0.42, 0.68),
            (0.34, 0.430, 0.40, 0.68),
            (0.86, 0.405, 0.42, 0.68),
            (0.06, 0.370, 0.50, 0.68),
            (0.64, 0.345, 0.56, 0.68),
            (1.10, 0.440, 0.36, 0.68),
        ):
            self._montagne(*sommet)

        self._colline(
            [(-0.30, 0.60), (0.0, 0.590), (0.20, 0.572), (0.46, 0.622)]
            + [(0.76, 0.585), (1.15, 0.61)],
            "#F2F7FE",
            "#C3D5EC",
        )
        self._sapins(30, 0.628, 0.036, 0.056, "#5C8590")
        self._sapins(24, 0.650, 0.048, 0.074, "#3A6668")
        self._sol(
            [(-0.30, 0.680), (0.0, 0.690), (0.25, 0.668), (0.60, 0.692), (1.15, 0.664)]
        )

        self._lac_gele(0.400, 0.712)
        self._chalet(0.085, 0.688, 0.044)
        self._chalet(0.715, 0.716, 0.076)
        self._traces()
        self._barriere(0.885, 1.12, 0.760, 0.038, "#8A6A50", neige=True)
        self._bonhomme(0.408, 0.812, 0.092)
        self._luge(0.700, 0.800, 0.052)

    def _montagne(self, s: float, v: float, demi: float, bas: float) -> None:
        """Sommet enneigé : un versant au soleil, l'autre à l'ombre."""

        cime = self._point(s, v)
        gauche, droite = self._point(s - demi, bas), self._point(s + demi, bas)
        arete = self._point(s + demi * 0.22, bas)
        milieu = QPointF(
            cime.x() - demi * 0.03 * self.etape.largeur, (cime.y() + arete.y()) / 2
        )

        for bord, roche, neige in (
            (gauche, "#93A9CB", "#FFFFFF"),
            (droite, "#64799F", "#C2D3EC"),
        ):
            versant = QPainterPath(cime)
            versant.lineTo(bord)
            versant.lineTo(arete)
            versant.lineTo(milieu)
            versant.closeSubpath()
            self._remplir(versant, roche, melanger(roche, "#DCE7F6", 0.62).name())

            # Neige, qui descend en langues le long du versant
            calotte = QPainterPath(cime)
            fin = 0.44
            calotte.lineTo(cime + (bord - cime) * fin)
            n = 5
            for i in range(1, n + 1):
                t = i / n
                largeur = cime + (bord - cime) * fin * (1 - t)
                hauteur = cime + (arete - cime) * fin * t
                point = largeur + hauteur - cime
                creux = 0.17 if i % 2 else -0.05
                calotte.lineTo(point + (arete - cime) * creux * (0.4 + 0.6 * (1 - t)))
            calotte.closeSubpath()
            self.painter.fillPath(calotte, self.lumiere(neige))

            # Couloirs de neige entre les rochers
            for part, longueur in ((0.30, 0.10), (0.52, 0.13), (0.74, 0.09)):
                haut = cime + (bord - cime) * 0.55 * part + (arete - cime) * 0.46
                bas_couloir = haut + (bord - cime) * 0.05 + (arete - cime) * longueur
                ecart = QPointF(self.h * 0.0045, 0)
                couloir = QPainterPath(haut)
                couloir.lineTo(bas_couloir - ecart)
                couloir.lineTo(bas_couloir + ecart)
                couloir.closeSubpath()
                self.painter.fillPath(couloir, avec_alpha(self.lumiere(neige), 190))

    def _sapins(
        self, n: int, v: float, petit: float, grand: float, couleur: str
    ) -> None:
        """Lisière de sapins poudrés de neige."""

        for i in range(n):
            s = self.DEBUT + (self.FIN - self.DEBUT) * (i + 0.5) / n
            haut = self.hasard.uniform(petit, grand)
            with self._repere(
                s + self.hasard.uniform(-0.014, 0.014),
                v + self.hasard.uniform(-0.012, 0.012),
                haut,
            ):
                self._forme("#4C3A34", (-0.04, 0.0), (0.04, 0.0), (0.0, -0.3))
                for etage in range(3):
                    demi, y = 0.32 - 0.075 * etage, -0.06 - 0.25 * etage
                    self._forme(couleur, (0, y - 0.46), (-demi, y), (demi, y))
                    self._forme(
                        "#EDF4FD", (0, y - 0.46), (-demi, y), (-demi * 0.25, y - 0.13)
                    )

    def _lac_gele(self, s: float, v: float) -> None:
        """Lac pris dans la glace, rayé par les patins."""

        with self._repere(s, v, 0.10):
            self._ovale(0.0, 0.03, 1.02, 0.205, "#B4CAE4")
            self._ovale(0.0, 0.00, 0.98, 0.185, "#A9D3EC")
            self._ovale(-0.12, -0.02, 0.72, 0.120, "#C9E6F6")
            for x0, y0, x1, y1 in (
                (-0.62, 0.02, -0.18, -0.07),
                (-0.30, 0.09, 0.22, 0.02),
                (0.10, -0.08, 0.52, -0.03),
                (0.20, 0.09, 0.60, 0.05),
            ):
                self._trait(
                    "#FFFFFF", 0.022, (x0, y0), ((x0 + x1) / 2, y0 - 0.03), (x1, y1)
                )

            # Patineur, les bras écartés
            self._trait("#3D4F78", 0.045, (0.30, -0.16), (0.27, -0.06), (0.24, 0.01))
            self._trait("#3D4F78", 0.045, (0.30, -0.16), (0.36, -0.08), (0.42, -0.06))
            self._trait("#D8443C", 0.070, (0.30, -0.18), (0.31, -0.27))
            self._trait("#D8443C", 0.035, (0.20, -0.28), (0.31, -0.25), (0.42, -0.30))
            self._ovale(0.315, -0.345, 0.040, 0.042, "#F2C9A8")
            self._ovale(0.312, -0.372, 0.042, 0.026, "#F0B03C")

    def _chalet(self, s: float, v: float, taille: float) -> None:
        """Chalet de bois sous la neige, avec sa fumée et ses bûches."""

        for i in range(20):
            t = i / 19
            self._pois(
                s + (0.036 + 0.050 * t) * taille / 0.076 + 0.011 * math.sin(6 * t) * t,
                v - taille * (1.26 + 1.75 * t),
                taille * (0.060 + 0.170 * t),
                taille * (0.070 + 0.130 * t),
                avec_alpha(self.lumiere("#FFFFFF"), round(62 * (1 - t) ** 0.8)),
            )
        with self._repere(s, v, taille):
            self._forme(
                "#8B5A48", (0.26, -0.55), (0.42, -0.55), (0.42, -1.18), (0.26, -1.18)
            )
            self._ovale(0.34, -1.19, 0.11, 0.05, "#FFFFFF")
        self._maison(s, v, taille, "#A9714A", "#FFFFFF", 0.85)
        with self._repere(s, v, taille):
            # Rondins de la façade, avant-toit et tas de bûches
            for y in (-0.14, -0.28, -0.42):
                self._trait("#8A5836", 0.018, (-0.60, y), (0.60, y))
            self._trait(
                "#7A4C30",
                0.055,
                (-0.74, -0.55),
                (0.0, -1.10),
                (0.0, -1.10),
                (0.74, -0.55),
            )
            self._trait("#FFFFFF", 0.075, (-0.74, -0.61), (-0.37, -0.88), (0.0, -1.16))
            self._trait("#DCE8F6", 0.075, (0.0, -1.16), (0.37, -0.88), (0.74, -0.61))
            for i, (x, y) in enumerate(
                (
                    (0.78, -0.07),
                    (0.92, -0.07),
                    (1.06, -0.07),
                    (0.85, -0.19),
                    (0.99, -0.19),
                )
            ):
                self._ovale(x, y, 0.072, 0.066, "#8A5A3A")
                self._ovale(x, y, 0.045, 0.042, "#DDB184" if i % 2 else "#CFA070")
            self._ovale(0.92, -0.27, 0.19, 0.045, "#FFFFFF")

    def _traces(self) -> None:
        """Traces de skis et pas dans la neige."""

        for ecart in (0.0, 0.014):
            self.painter.save()
            self._ligne(
                avec_alpha(self.lumiere("#9DB6D8"), 150),
                0.0034,
                (0.98 + ecart, 0.690),
                (0.90 + ecart, 0.735),
                (0.97 + ecart, 0.785),
                (0.88 + ecart, 0.835),
            )
            self.painter.restore()
        for i in range(11):
            t = i / 10
            self._pois(
                0.690 - 0.215 * t + (0.010 if i % 2 else -0.010),
                0.738 + 0.066 * t,
                0.0030,
                0.0021,
                avec_alpha(self.lumiere("#8FA9CE"), 190),
            )

    def _bonhomme(self, s: float, v: float, taille: float) -> None:
        """Bonhomme de neige, avec son chapeau et son écharpe."""

        with self._repere(s, v, taille):
            self.painter.setBrush(avec_alpha("#5E7AA8", 60))
            self.painter.drawEllipse(QRectF(-0.26, -0.035, 0.70, 0.085))
            for y, r in ((-0.21, 0.235), (-0.53, 0.170), (-0.79, 0.130)):
                self._ovale(0.012, y, r, r * 0.97, "#B9CDE8")
                self._ovale(-0.012, y - 0.008, r * 0.93, r * 0.91, "#FFFFFF")
            self._trait(
                "#6B4A36", 0.028, (-0.14, -0.55), (-0.27, -0.64), (-0.36, -0.75)
            )
            self._trait("#6B4A36", 0.028, (0.15, -0.55), (0.28, -0.60), (0.37, -0.71))
            self._trait(
                "#D8362F", 0.072, (-0.12, -0.675), (0.0, -0.645), (0.12, -0.675)
            )
            self._trait("#D8362F", 0.066, (0.07, -0.655), (0.11, -0.56), (0.10, -0.47))
            for x, y in ((-0.045, -0.82), (0.045, -0.82), (0.0, -0.50), (0.0, -0.40)):
                self._ovale(x, y, 0.017, 0.018, "#2B2B36")
            self._forme("#F08A2C", (0.0, -0.80), (0.13, -0.765), (0.0, -0.755))
            self._trait("#2E3348", 0.040, (-0.16, -0.895), (0.16, -0.895))
            self._forme(
                "#2E3348", (-0.10, -0.90), (0.10, -0.90), (0.09, -1.08), (-0.09, -1.08)
            )
            self._trait("#D8362F", 0.030, (-0.09, -0.935), (0.09, -0.935))

    def _luge(self, s: float, v: float, taille: float) -> None:
        """Petite luge de bois."""

        with self._repere(s, v, taille):
            self._trait(
                "#B5302A",
                0.055,
                (-0.50, 0.0),
                (0.30, 0.0),
                (0.50, -0.10),
                (0.46, -0.26),
            )
            for x in (-0.32, 0.16):
                self._trait("#8A5A3A", 0.050, (x, -0.01), (x, -0.20))
            self._trait("#C98F58", 0.095, (-0.46, -0.24), (0.38, -0.24))
            self._trait("#E5B57E", 0.040, (-0.46, -0.262), (0.38, -0.262))
            self._trait("#8A5A3A", 0.026, (0.46, -0.26), (0.66, -0.16), (0.74, -0.02))

    # 1.2 -- Premier plan ------------------------------------------------------

    def _premier_plan(self) -> None:
        """Congères, herbes gelées et houx."""

        self._colline(
            [(-0.30, 0.955), (-0.08, 0.972), (0.18, 0.950), (0.42, 0.975)]
            + [(0.68, 0.952), (0.92, 0.974), (1.15, 0.955)],
            "#FFFFFF",
            "#D3E1F3",
            bas=1.02,
        )
        for s in (-0.10, 0.36, 0.62, 1.06):
            self._touffe(s, 0.978, 0.040, "#B99C74", "#D9C3A0", brins=5)
        for s in (0.17, 0.83):
            with self._repere(self._entiere(s, 0.040), 0.985, 0.060):
                for x, y, tour in (
                    (-0.36, -0.10, -30),
                    (0.34, -0.12, 28),
                    (-0.14, -0.40, -62),
                    (0.16, -0.42, 60),
                    (0.0, -0.16, 0),
                    (-0.42, -0.36, -48),
                    (0.44, -0.36, 46),
                ):
                    self.painter.save()
                    self.painter.translate(x, y)
                    self.painter.rotate(tour)
                    self._ovale(0, 0, 0.215, 0.105, "#1E5A3C")
                    self._ovale(-0.02, -0.025, 0.165, 0.055, "#3E8A58")
                    self.painter.restore()
                for x, y in ((-0.06, -0.24), (0.09, -0.20), (0.02, -0.36)):
                    self._ovale(x, y, 0.080, 0.078, "#C3262A")
                    self._ovale(x - 0.025, y - 0.028, 0.024, 0.022, "#FFD9D4")
