################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_6/onglet_4_6_3                   #
# Onglet 4.6.3.6 – Paysage de l'été                                            #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import math

from PyQt6.QtCore import QPointF, Qt
from PyQt6.QtGui import QPainterPath, QRadialGradient

from _0_Utilitaires._0_02_couleurs import avec_alpha, melanger
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_3.onglet_4_6_3_03_paysage import (
    Paysage,
)
from _4_Interface._4_3_Dessins._4_3_0_outils import crayon


# 1 -- Été ---------------------------------------------------------------------


class Ete(Paysage):
    """Provence : moulin, blés et leurs bottes, lavande, ruches et tournesols."""

    CIEL = ("#45ACEC", "#D5F0FB")
    SOL = ("#DCCB72", "#A9A048")

    # 1.1 -- Fond --------------------------------------------------------------

    def _fond(self) -> None:
        """Dessine les lointains de l'été."""

        self._astre()
        self._nuage(0.14, 0.335, 0.058)
        self._nuage(0.92, 0.300, 0.050)

        self._colline(
            [(-0.30, 0.455), (-0.10, 0.50), (0.16, 0.445), (0.40, 0.500)]
            + [(0.72, 0.440), (1.15, 0.495)],
            "#9AA9D8",
            "#B4C4DE",
        )
        self._colline(
            [
                (-0.30, 0.565),
                (0.02, 0.520),
                (0.30, 0.560),
                (0.62, 0.520),
                (1.15, 0.565),
            ],
            "#8DB07A",
            "#A8BE74",
        )
        for i in range(30):
            s = self.DEBUT + (self.FIN - self.DEBUT) * i / 29
            v = 0.562 + 0.010 * math.sin(s * 8)
            self._pois(s, v, 0.0070, 0.0062, self.lumiere("#5F8A54"))
            self._pois(s - 0.005, v - 0.002, 0.0042, 0.0034, self.lumiere("#93B470"))
        self._moulin(0.070, 0.566, 0.112)

        self._bles()
        self._mas()
        self._lavande()

        self._sol(
            [(-0.30, 0.730), (0.0, 0.738), (0.25, 0.724), (0.65, 0.742), (1.15, 0.726)]
        )
        self._muret(0.60, 1.12, 0.776)

        for _ in range(26):
            self._touffe(
                *self._semer(0.760, 0.0, 0.002),
                self.hasard.uniform(0.013, 0.021),
                "#B59B45",
                "#8F9A48",
                "#EAD88A",
                brins=4,
            )
        for _ in range(40):
            s, v = self._semer(0.755, 0.0062, 0.014)
            tige = self._point(s, v)
            self.painter.setPen(crayon(self.lumiere("#6C8A3C"), self.h * 0.0025))
            self.painter.drawLine(tige, tige + QPointF(0, self.h * 0.012))
            self._pois(s, v, 0.0062, 0.0050, self.lumiere("#E4342C"))
            self._pois(s, v + 0.001, 0.0018, 0.0018, self.lumiere("#3A1418"))
        for i, couleur in enumerate(("#F4F1E4", "#8CC4E4", "#F6C95A")):
            self._ruche(0.355 + 0.072 * i, 0.790 + 0.006 * (i % 2), 0.047, couleur)

    def _astre(self) -> None:
        """Le jour, le soleil ; la nuit, la lune à la même place."""

        rayon = self.h * 0.056
        centre = self._place_dans_le_ciel(0.070, haut=0.200, bas=0.436)
        halo = QRadialGradient(centre, rayon * 3.4)
        for t, alpha in ((0.0, 190), (0.29, 120), (0.55, 40), (1.0, 0)):
            halo.setColorAt(
                t,
                avec_alpha(
                    melanger("#FFF1B0", "#AFC2F0", self.nuit),
                    round(alpha * (1 - 0.45 * self.nuit)),
                ),
            )
        self.painter.setPen(Qt.PenStyle.NoPen)
        self.painter.setBrush(halo)
        self.painter.drawEllipse(centre, rayon * 3.4, rayon * 3.4)
        self.painter.setBrush(melanger("#FFD84A", "#F3F1DF", self.nuit))
        self.painter.drawEllipse(centre, rayon, rayon)
        for dx, dy, r in ((-0.3, -0.2, 0.22), (0.28, 0.12, 0.16), (-0.08, 0.42, 0.13)):
            self.painter.setBrush(avec_alpha("#B9BCC4", round(120 * self.nuit)))
            self.painter.drawEllipse(
                centre + QPointF(dx, dy) * rayon, r * rayon, r * rayon
            )

    def _moulin(self, s: float, v: float, taille: float) -> None:
        """Moulin à vent, au sommet de la colline."""

        with self._repere(s, v, taille):
            self._forme(
                "#F5E8D0", (-0.21, 0.06), (0.06, 0.06), (0.04, -0.62), (-0.155, -0.62)
            )
            self._forme(
                "#D2BC9A", (0.06, 0.06), (0.21, 0.06), (0.155, -0.62), (0.04, -0.62)
            )
            self._souple(
                "#8E5A44", (-0.20, -0.60), (0.0, -0.92), (0.20, -0.60), (0.0, -0.57)
            )
            self._forme(
                "#7A5238", (-0.06, 0.06), (0.06, 0.06), (0.06, -0.15), (-0.06, -0.15)
            )
            self._ovale(-0.01, -0.36, 0.045, 0.050, self._vitre())
            for i in range(4):
                self.painter.save()
                self.painter.translate(0.0, -0.66)
                self.painter.rotate(24 + 90 * i)
                self._forme(
                    "#FFF8EA",
                    (0.03, -0.10),
                    (0.15, -0.10),
                    (0.15, -0.58),
                    (0.03, -0.58),
                )
                for y in (-0.22, -0.34, -0.46):
                    self._trait("#A98A66", 0.014, (0.02, y), (0.15, y))
                self._trait("#6E4C38", 0.030, (0, 0), (0.0, -0.60))
                self.painter.restore()
            self._ovale(0, -0.66, 0.045, 0.045, "#6E4C38")

    def _bles(self) -> None:
        """Blés mûrs, leurs sillons et leurs bottes de paille."""

        self._colline(
            [
                (-0.30, 0.600),
                (-0.06, 0.582),
                (0.22, 0.600),
                (0.58, 0.568),
                (1.15, 0.600),
            ],
            "#F5D877",
            "#E2B84E",
        )
        for i in range(38):
            s = self.DEBUT + (self.FIN - self.DEBUT) * i / 37
            p = self._point(s, 0.596 + 0.012 * math.sin(s * 6 + 2.4))
            self.painter.setPen(
                crayon(avec_alpha(self.lumiere("#C8963A"), 120), self.h * 0.0030)
            )
            self.painter.drawLine(p, self._point(s + (s - 0.5) * 0.12, 0.655))
        for s, v, taille in (
            (0.605, 0.606, 0.022),
            (0.715, 0.600, 0.020),
            (0.790, 0.624, 0.027),
            (0.960, 0.612, 0.023),
            (0.150, 0.620, 0.025),
            (-0.12, 0.612, 0.022),
        ):
            with self._repere(s, v, taille):
                self.painter.setBrush(avec_alpha("#5A3C10", 60))
                self.painter.drawEllipse(QPointF(0.12, 0.02), 0.66, 0.13)
                self._souple(
                    "#C99334",
                    (-0.45, -0.72),
                    (0.34, -0.72),
                    (0.56, -0.36),
                    (0.34, 0.0),
                    (-0.45, 0.0),
                )
                self._ovale(-0.36, -0.36, 0.30, 0.37, "#F0C860")
                self._ovale(-0.36, -0.36, 0.17, 0.22, "#D9A640")
                self._ovale(-0.36, -0.36, 0.07, 0.09, "#F6DA88")

    def _mas(self) -> None:
        """Mas de pierre, entre ses cyprès."""

        for s, haut in ((0.300, 0.078), (0.330, 0.094), (0.515, 0.062)):
            p, cote = self._point(s, 0.634), self.h * haut
            self.painter.setPen(Qt.PenStyle.NoPen)
            self.painter.setBrush(self.lumiere("#2F5E3C"))
            self.painter.drawEllipse(
                QPointF(p.x(), p.y() - cote / 2), cote * 0.15, cote / 2
            )
            self.painter.setBrush(self.lumiere("#558A4C"))
            self.painter.drawEllipse(
                QPointF(p.x() - cote * 0.05, p.y() - cote * 0.52),
                cote * 0.065,
                cote * 0.40,
            )
        self._maison(0.470, 0.632, 0.036, "#E6CDA2", "#C06C44", 0.45)
        self._maison(0.408, 0.638, 0.058, "#F0D9B0", "#D07A4E", 0.45)

    def _lavande(self) -> None:
        """Rangs de lavande qui filent vers l'horizon."""

        haut, bas = 0.648, 0.752
        champ = QPainterPath(self._point(self.DEBUT, haut))
        champ.lineTo(self._point(self.FIN, haut))
        champ.lineTo(self._point(self.FIN, bas))
        champ.lineTo(self._point(self.DEBUT, bas))
        champ.closeSubpath()
        self._remplir(champ, "#A9A878", "#B5A35C")
        for i in range(27):
            u = (i - 13) / 9
            for largeur, couleur, ecart in (
                (1.00, "#6A4FA6", 0.0),
                (0.60, "#9477D0", -0.10),
                (0.22, "#C3ABEE", -0.18),
            ):
                loin, pres = 0.0105 * largeur, 0.0290 * largeur
                a = 0.5 + 0.56 * u + ecart * 0.020
                b = 0.5 + 1.10 * u + ecart * 0.055
                rang = QPainterPath(self._point(a - loin, haut))
                rang.lineTo(self._point(a + loin, haut))
                rang.lineTo(self._point(b + pres, bas))
                rang.lineTo(self._point(b - pres, bas))
                rang.closeSubpath()
                self.painter.fillPath(rang, self.lumiere(couleur))
            # Épis, plus gros vers l'avant
            for k in range(9):
                t = ((k + 0.5) / 9) ** 1.4
                s = 0.5 + (0.56 + 0.54 * t) * u + self.hasard.uniform(-0.010, 0.010)
                self._pois(
                    s,
                    haut + (bas - haut) * t,
                    0.0016 + 0.0022 * t,
                    0.0022 + 0.0030 * t,
                    self.lumiere(self.hasard.choice(("#B59BE8", "#7D61BC", "#D2BFF4"))),
                )

    def _muret(self, debut: float, fin: float, v: float) -> None:
        """Muret de pierres sèches, coiffé de dalles."""

        pierres = ("#D8CBB2", "#BFAE90", "#E6DCC8", "#CBBB9E")
        for rang in range(4):
            s = debut + 0.014 * (rang % 2)
            while s < fin:
                large = self.hasard.uniform(0.0075, 0.0125)
                y, haute = v - 0.0088 * rang, 0.0050
                # Joint sombre, puis la pierre
                self._pois(
                    s,
                    y + 0.0012,
                    large + 0.0014,
                    haute + 0.0010,
                    self.lumiere("#7E6C4E"),
                )
                self._pois(
                    s, y, large, haute, self.lumiere(self.hasard.choice(pierres))
                )
                s += large * 2.05 * self.h / self.etape.largeur

    def _ruche(self, s: float, v: float, taille: float, couleur: str) -> None:
        """Ruche de bois peint, et quelques abeilles autour."""

        sombre = melanger(couleur, "#3A3030", 0.24).name()
        with self._repere(s, v, taille):
            for x in (-0.26, 0.26):
                self._trait("#7A5A40", 0.07, (x, 0.0), (x, -0.14))
            self._forme(
                couleur, (-0.36, -0.12), (0.16, -0.12), (0.16, -0.72), (-0.36, -0.72)
            )
            self._forme(
                sombre, (0.16, -0.12), (0.36, -0.12), (0.36, -0.72), (0.16, -0.72)
            )
            self._trait(sombre, 0.035, (-0.34, -0.42), (0.34, -0.42))
            self._forme(
                "#A9B2BE", (-0.44, -0.70), (0.44, -0.70), (0.38, -0.84), (-0.38, -0.84)
            )
            self._trait("#4A3428", 0.055, (-0.22, -0.20), (0.02, -0.20))
            for x, y in ((-0.50, -0.95), (0.30, -1.10), (0.56, -0.62)):
                self._ovale(x, y, 0.050, 0.036, "#E8A81E")
                self._ovale(x + 0.012, y - 0.038, 0.036, 0.026, "#FFFFFF")

    # 1.2 -- Premier plan ------------------------------------------------------

    def _premier_plan(self) -> None:
        """Herbes blondes et tournesols."""

        for i in range(24):
            s = self.DEBUT + (self.FIN - self.DEBUT) * (i + self.hasard.random()) / 24
            self._touffe(
                s,
                1.004,
                self.hasard.uniform(0.030, 0.056),
                "#8C9440",
                "#C9B24E",
                "#EAD67E",
            )
        for s, taille in (
            (-0.150, 0.100),
            (0.140, 0.112),
            (0.235, 0.086),
            (0.450, 0.098),
            (0.700, 0.088),
            (0.800, 0.114),
            (1.080, 0.100),
        ):
            self._tournesol(s, taille)

    def _tournesol(self, s: float, taille: float) -> None:
        """Tournesol, la fleur tournée vers la lumière."""

        with self._repere(self._entiere(s, taille * 0.36), 1.006, taille):
            self._trait("#4F7F34", 0.050, (0.03, 0.0), (0.03, -0.40), (0.0, -0.72))
            self._souple(
                "#5E9440", (0.02, -0.30), (0.20, -0.46), (0.34, -0.38), (0.18, -0.28)
            )
            self._souple(
                "#4F7F34", (0.02, -0.20), (-0.16, -0.36), (-0.30, -0.28), (-0.15, -0.18)
            )
            for rayon, large, couleurs, decalage in (
                (0.190, 0.052, ("#E8980E", "#F0A81C"), 0.0),
                (0.165, 0.048, ("#FFC928", "#FFD84E"), 0.5),
            ):
                for k in range(13):
                    self.painter.save()
                    self.painter.translate(-0.01, -0.78)
                    self.painter.rotate(360 * (k + decalage) / 13)
                    self._ovale(0, -rayon * 0.72, large, rayon * 0.46, couleurs[k % 2])
                    self.painter.restore()
            self._ovale(-0.01, -0.78, 0.105, 0.100, "#5A3216")
            self._ovale(-0.02, -0.79, 0.070, 0.065, "#7E4C22")
