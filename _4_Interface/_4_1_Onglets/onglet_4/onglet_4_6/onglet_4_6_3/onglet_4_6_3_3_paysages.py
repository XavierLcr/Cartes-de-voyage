################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_6/onglet_4_6_3                   #
# Onglet 4.6.3.3 – Paysages des quatre saisons                                 #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import math
import random

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QLinearGradient, QPainter, QPainterPath, QRadialGradient

from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_2.onglet_4_6_2_2_lumiere import (
    Lumiere,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_3.onglet_4_6_3_2_trace import (
    Etape,
    Trace,
)
from _4_Interface._4_3_Dessins._4_3_2_Mer._4_3_2_00_outils import (
    courbe,
    crayon,
    melanger,
    translucide,
)

# Couleurs de chaque saison : le ciel en plein jour, puis le sol, du fond vers
# la route
CIELS = {
    "hiver": ("#9DBBDD", "#EDF3FB"),
    "printemps": ("#8FD0F2", "#EAF8F4"),
    "ete": ("#45ACEC", "#D5F0FB"),
    "automne": ("#86AEE0", "#FFDCC2"),
}
SOLS = {
    "hiver": ("#F4F8FE", "#CFDDF0"),
    "printemps": ("#9CD465", "#5FA544"),
    "ete": ("#D9C668", "#A9A048"),
    "automne": ("#D3A254", "#9A6E36"),
}


# 1 -- Paysage d'une saison ----------------------------------------------------


class _Paysage:
    """
    Paysage d'une saison entière, dont on ne voit parfois que quelques mois.

    Les abscisses vont de 0 à 1 le long de la saison, les hauteurs de 0 à 1 du
    haut au bas de la carte. Les tailles sont en parts de la hauteur.
    """

    def __init__(
        self, painter: QPainter, trace: Trace, etape: Etape, palette: dict
    ) -> None:
        self.painter = painter
        self.trace = trace
        self.etape = etape
        self.h = trace.rect.height()
        self.nuit = palette["nuit"]
        self.palette = palette
        self.lumiere = Lumiere(palette)
        self.hasard = random.Random(etape.saison)

    # 1.1 -- Outils ------------------------------------------------------------

    def _point(self, s: float, v: float) -> QPointF:
        return QPointF(
            self.etape.origine + s * self.etape.largeur,
            self.trace.y(v),
        )

    def _place_dans_le_ciel(self, demi: float, haut: float, bas: float) -> QPointF:
        """
        Centre d'un élément du ciel, au milieu de ce qu'on voit de la saison.

        demi : sa demi-largeur ; haut : sa hauteur habituelle ; bas : celle qu'il
        prend si la plaque du total le cachait.
        """

        x = (self.etape.gauche + self.etape.droite) / 2
        plaque = self.trace.plaque
        cache = plaque.left() - demi * self.h < x < plaque.right() + demi * self.h
        return QPointF(x, self.trace.y(bas if cache else haut))

    def _remplir(self, chemin: QPainterPath, *couleurs) -> None:
        """Remplit une forme d'un dégradé vertical de couleurs éclairées."""

        cadre = chemin.boundingRect()
        degrade = QLinearGradient(0, cadre.top(), 0, cadre.bottom())
        for i, couleur in enumerate(couleurs):
            degrade.setColorAt(i / max(1, len(couleurs) - 1), self.lumiere(couleur))
        self.painter.fillPath(chemin, degrade)

    def _colline(self, points: list, *couleurs, bas: float = 0.84) -> None:
        """Colline dont la crête passe par des points (abscisse, hauteur)."""

        crete = [self._point(s, v) for s, v in points]
        chemin = courbe([(p.x(), p.y()) for p in crete])
        chemin.lineTo(crete[-1].x(), self.trace.y(bas))
        chemin.lineTo(crete[0].x(), self.trace.y(bas))
        chemin.closeSubpath()
        self._remplir(chemin, *couleurs)

    def _pois(self, s: float, v: float, rx: float, ry: float, couleur) -> None:
        """Petite tache ronde ou ovale."""

        self.painter.setPen(Qt.PenStyle.NoPen)
        self.painter.setBrush(couleur)
        self.painter.drawEllipse(self._point(s, v), rx * self.h, ry * self.h)

    def _arbrisseau(self, s: float, v: float, taille: float, *teintes: str) -> None:
        """
        Arbre lointain : une masse d'ombre, et des touches de feuillage plus
        claires du côté de la lumière.

        teintes : couleurs de l'ombre à la lumière.
        """

        centre, rayon = self._point(s, v), taille * self.h
        self.painter.setPen(Qt.PenStyle.NoPen)
        self.painter.setBrush(self.lumiere(teintes[0]))
        self.painter.drawEllipse(centre, rayon * 0.90, rayon)

        touches = []
        for _ in range(11):
            tour = self.hasard.uniform(0, math.tau)
            ecart = 0.95 * math.sqrt(self.hasard.random())
            dx, dy = ecart * math.cos(tour), ecart * math.sin(tour)
            touches.append((-0.6 * dx - 0.8 * dy + self.hasard.gauss(0, 0.2), dx, dy))
        for clarte, dx, dy in sorted(touches):
            self.painter.setBrush(
                self.lumiere(
                    teintes[0 if clarte < -0.25 else 1 if clarte < 0.35 else 2]
                )
            )
            self.painter.drawEllipse(
                centre + QPointF(dx, dy) * rayon, rayon * 0.40, rayon * 0.32
            )

    def _maison(
        self, s: float, v: float, taille: float, mur: str, toit: str, pente: float
    ) -> None:
        """Petite maison, dont la fenêtre s'allume la nuit."""

        p, unite = self._point(s, v), taille * self.h
        demi, haut = unite * 0.62, unite * 0.62
        self.painter.setPen(Qt.PenStyle.NoPen)
        facade = QLinearGradient(p.x() - demi, 0, p.x() + demi, 0)
        facade.setColorAt(0.0, self.lumiere(mur))
        facade.setColorAt(1.0, self.lumiere(melanger(mur, "#3A3550", 0.26)))
        self.painter.fillRect(
            QRectF(p.x() - demi, p.y() - haut, 2 * demi, haut), facade
        )

        forme = QPainterPath(QPointF(p.x() - demi * 1.25, p.y() - haut * 0.92))
        forme.lineTo(p.x(), p.y() - haut * (1 + pente))
        forme.lineTo(p.x() + demi * 1.25, p.y() - haut * 0.92)
        forme.closeSubpath()
        self._remplir(forme, toit, melanger(toit, "#2A2036", 0.18).name())

        vitre = melanger(self.lumiere("#5A6A86"), "#FFD776", self.nuit)
        for cote in (-0.42, 0.42):
            self.painter.setBrush(vitre)
            self.painter.drawRect(
                QRectF(
                    p.x() + demi * cote - unite * 0.10,
                    p.y() - haut * 0.68,
                    unite * 0.20,
                    unite * 0.22,
                )
            )
        self.painter.setBrush(self.lumiere("#6B4630"))
        self.painter.drawRect(
            QRectF(
                p.x() - unite * 0.09, p.y() - unite * 0.32, unite * 0.18, unite * 0.32
            )
        )

    # 1.2 -- Ciel et sol -------------------------------------------------------

    def dessiner(self) -> None:
        """Dessine le paysage, entre les limites de l'étape."""

        gauche, largeur = self.etape.cadre
        rect = self.trace.rect
        self.painter.save()
        self.painter.setClipRect(
            QRectF(gauche, rect.top(), largeur, rect.height()),
            Qt.ClipOperation.IntersectClip,
        )

        # La nuit, à l'aube et au crépuscule, l'heure compte plus que la saison
        part = 0.30 + 0.62 * self.palette["jour"]
        haut, bas = CIELS[self.etape.saison]
        ciel = QLinearGradient(0, rect.top(), 0, self.trace.y(0.62))
        ciel.setColorAt(
            0.0, melanger(self.palette["ciel_haut"], self.lumiere(haut), part)
        )
        ciel.setColorAt(
            1.0, melanger(self.palette["ciel_bas"], self.lumiere(bas), part)
        )
        self.painter.fillRect(
            QRectF(gauche, rect.top(), largeur, rect.height() * 0.85), ciel
        )
        self._dessiner_etoiles()
        getattr(self, f"_dessiner_{self.etape.saison}")()

        self.painter.restore()

    def _dessiner_etoiles(self) -> None:
        if self.nuit <= 0.05:
            return
        for _ in range(22):
            cote = self.hasard.uniform(0.0016, 0.0042)
            self._pois(
                self.hasard.random(),
                self.hasard.uniform(0.03, 0.40),
                cote,
                cote,
                QColor(255, 250, 226, round(self.hasard.uniform(110, 240) * self.nuit)),
            )

    def _nuage(self, s: float, v: float, taille: float) -> None:
        """Petit nuage à fond plat."""

        couleur = self.palette["nuage"]
        for dx, dy, r in (
            (-0.62, 0.02, 0.30),
            (-0.25, -0.16, 0.42),
            (0.22, -0.10, 0.38),
            (0.62, 0.04, 0.27),
        ):
            centre = self._point(s, v) + QPointF(dx, dy) * taille * self.h
            degrade = QLinearGradient(
                0, centre.y() - r * taille * self.h, 0, centre.y() + r * taille * self.h
            )
            degrade.setColorAt(0.0, translucide(couleur, 235))
            degrade.setColorAt(1.0, translucide(couleur, 120))
            self.painter.setPen(Qt.PenStyle.NoPen)
            self.painter.setBrush(degrade)
            self.painter.drawEllipse(
                centre, r * taille * self.h * 1.25, r * taille * self.h * 0.72
            )

    def _sol(self, points: list) -> None:
        """Dernier plan, sur lequel poussent les arbres du bord de la route."""

        clair, sombre = SOLS[self.etape.saison]
        self._colline(points, clair, sombre, bas=1.02)

    # 1.3 -- Hiver -------------------------------------------------------------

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

    def _dessiner_hiver(self) -> None:
        self._nuage(0.80, 0.22, 0.085)
        for sommet in (
            (0.34, 0.430, 0.40, 0.68),
            (0.84, 0.405, 0.42, 0.68),
            (0.04, 0.375, 0.52, 0.68),
            (0.62, 0.345, 0.56, 0.68),
            (1.08, 0.440, 0.36, 0.68),
        ):
            self._montagne(*sommet)
        self._colline(
            [(-0.1, 0.60), (0.18, 0.575), (0.45, 0.625), (0.75, 0.585), (1.1, 0.61)],
            "#F2F7FE",
            "#C3D5EC",
        )

        # Forêt de petits sapins
        for i in range(26):
            s = -0.02 + 1.04 * i / 25 + self.hasard.uniform(-0.012, 0.012)
            v = 0.640 + self.hasard.uniform(-0.016, 0.016)
            haut = self.hasard.uniform(0.040, 0.066)
            pied = self._point(s, v)
            for etage in range(3):
                demi = haut * self.h * (0.34 - 0.075 * etage)
                y = pied.y() - haut * self.h * 0.26 * etage
                forme = QPainterPath(QPointF(pied.x(), y - haut * self.h * 0.50))
                forme.lineTo(pied.x() - demi, y)
                forme.lineTo(pied.x() + demi, y)
                forme.closeSubpath()
                self.painter.fillPath(forme, self.lumiere("#3F6B6C"))
                forme = QPainterPath(QPointF(pied.x(), y - haut * self.h * 0.50))
                forme.lineTo(pied.x() - demi, y)
                forme.lineTo(pied.x() - demi * 0.25, y - haut * self.h * 0.12)
                forme.closeSubpath()
                self.painter.fillPath(forme, self.lumiere("#EAF2FC"))

        self._sol([(-0.1, 0.685), (0.25, 0.665), (0.60, 0.690), (1.1, 0.660)])

        # Chalet sous la neige, et sa fumée
        for i in range(7):
            self._pois(
                0.765 + 0.012 * math.sin(i * 0.9) + 0.006 * i,
                0.590 - 0.021 * i,
                0.006 + 0.0022 * i,
                0.006 + 0.0022 * i,
                translucide(self.lumiere("#FFFFFF"), 150 - 19 * i),
            )
        cheminee = self._point(0.765, 0.640)
        self.painter.fillRect(
            QRectF(
                cheminee.x(),
                cheminee.y() - 0.045 * self.h,
                0.012 * self.h,
                0.04 * self.h,
            ),
            self.lumiere("#8B5A48"),
        )
        self._maison(0.730, 0.700, 0.072, "#A9714A", "#FFFFFF", 0.85)

    # 1.4 -- Printemps ---------------------------------------------------------

    def _dessiner_printemps(self) -> None:
        self._nuage(0.62, 0.17, 0.095)
        self._nuage(0.24, 0.30, 0.060)

        # Arc-en-ciel léger, comme après une giboulée
        self.painter.setBrush(Qt.BrushStyle.NoBrush)
        centre = self._point(0.86, 0.66)
        for i, couleur in enumerate(
            ("#F2787C", "#F8AE62", "#F8E27A", "#8FD88A", "#7DB9F0", "#A995E6")
        ):
            rayon = self.h * (0.335 - 0.0105 * i)
            self.painter.setPen(
                crayon(
                    translucide(couleur, round(120 * (1 - 0.85 * self.nuit))),
                    self.h * 0.0115,
                )
            )
            self.painter.drawEllipse(centre, rayon * 1.12, rayon)

        self._colline(
            [(-0.1, 0.52), (0.20, 0.455), (0.50, 0.515), (0.82, 0.465), (1.1, 0.52)],
            "#9CCFB4",
            "#8DC79A",
        )
        self._colline(
            [(-0.1, 0.56), (0.18, 0.575), (0.52, 0.530), (0.80, 0.585), (1.1, 0.545)],
            "#8BCB74",
            "#74B862",
        )

        # Verger en fleurs, en rangs
        for rang in range(3):
            for i in range(8):
                s = 0.38 + (0.066 + 0.005 * rang) * i + 0.030 * (rang % 2)
                v = 0.567 + 0.027 * rang + 0.010 * math.sin(i * 0.8)
                pied = self._point(s, v + 0.006)
                self.painter.setPen(crayon(self.lumiere("#6E5146"), self.h * 0.0030))
                self.painter.drawLine(pied, pied + QPointF(0, self.h * 0.012))
                teintes = (
                    ("#D98FAE", "#F2B3CA", "#FFE3EC")
                    if (i + rang) % 3
                    else ("#CDB9C6", "#EFE2EA", "#FFFFFF")
                )
                self._arbrisseau(s, v, 0.0120 + 0.0014 * rang, *teintes)

        # Village et son clocher
        for s, v, taille in ((0.10, 0.605, 0.042), (0.25, 0.612, 0.040)):
            self._maison(s, v, taille, "#F6E9D6", "#C9674C", 0.75)
        base = self._point(0.175, 0.605)
        demi = self.h * 0.0125
        self.painter.fillRect(
            QRectF(
                base.x() - demi, base.y() - self.h * 0.075, 2 * demi, self.h * 0.075
            ),
            self.lumiere("#EFE0CB"),
        )
        fleche = QPainterPath(
            QPointF(base.x() - demi * 1.25, base.y() - self.h * 0.073)
        )
        fleche.lineTo(base.x(), base.y() - self.h * 0.128)
        fleche.lineTo(base.x() + demi * 1.25, base.y() - self.h * 0.073)
        fleche.closeSubpath()
        self._remplir(fleche, "#7C8CA8", "#566482")
        self._pois(
            0.175,
            0.605 - 0.054,
            0.0050,
            0.0065,
            melanger(self.lumiere("#5A6A86"), "#FFD776", self.nuit),
        )

        self._sol([(-0.1, 0.650), (0.28, 0.625), (0.62, 0.665), (1.1, 0.630)])

        # Moutons
        for s, v, sens in ((0.43, 0.690, 1), (0.50, 0.706, -1), (0.72, 0.694, 1)):
            laine, ombre = self.lumiere("#FFFFFF"), self.lumiere("#D5DAE2")
            sombre = self.lumiere("#3B3A44")
            for patte in (-0.008, 0.006):
                p = self._point(s, v) + QPointF(patte * self.h, 0)
                self.painter.setPen(crayon(sombre, self.h * 0.0036))
                self.painter.drawLine(p, p + QPointF(0, self.h * 0.013))
            for dx, dy, r, couleur in (
                (0.000, 0.002, 0.0125, ombre),
                (-0.008, -0.003, 0.0095, laine),
                (0.001, -0.006, 0.0105, laine),
                (0.009, -0.003, 0.0090, laine),
            ):
                self.painter.setPen(Qt.PenStyle.NoPen)
                self.painter.setBrush(couleur)
                self.painter.drawEllipse(
                    self._point(s, v) + QPointF(dx, dy) * self.h, r * self.h, r * self.h
                )
            self.painter.setBrush(sombre)
            self.painter.drawEllipse(
                self._point(s, v) + QPointF(0.0165 * sens, -0.005) * self.h,
                self.h * 0.0062,
                self.h * 0.0052,
            )

        self._fleurs(64, ("#FFFFFF", "#FFE266", "#F58FB4", "#FFFFFF", "#B79BEA"))

    def _fleurs(self, n: int, couleurs: tuple, taille: float = 0.0042) -> None:
        """Sème des fleurs dans l'herbe, plus grandes au premier plan."""

        for _ in range(n):
            profondeur = self.hasard.random() ** 0.7
            v = 0.680 + 0.148 * profondeur
            cote = taille * (0.55 + 0.65 * profondeur)
            self._pois(
                self.hasard.random(),
                v,
                cote,
                cote * 0.85,
                self.lumiere(self.hasard.choice(couleurs)),
            )

    # 1.5 -- Été ---------------------------------------------------------------

    def _dessiner_ete(self) -> None:
        # Le jour, le soleil ; la nuit, la lune à la même place
        rayon = self.h * 0.060
        centre = self._place_dans_le_ciel(0.075, haut=0.200, bas=0.350)
        couleur = melanger("#FFD84A", "#F3F1DF", self.nuit)
        halo = QRadialGradient(centre, rayon * 3.4)
        for t, alpha in ((0.0, 190), (0.29, 120), (0.55, 40), (1.0, 0)):
            halo.setColorAt(
                t,
                translucide(
                    melanger("#FFF1B0", "#AFC2F0", self.nuit),
                    round(alpha * (1 - 0.45 * self.nuit)),
                ),
            )
        self.painter.setPen(Qt.PenStyle.NoPen)
        self.painter.setBrush(halo)
        self.painter.drawEllipse(centre, rayon * 3.4, rayon * 3.4)
        self.painter.setBrush(couleur)
        self.painter.drawEllipse(centre, rayon, rayon)
        for dx, dy, r in ((-0.3, -0.2, 0.22), (0.28, 0.12, 0.16), (-0.08, 0.42, 0.13)):
            self.painter.setBrush(translucide("#B9BCC4", round(120 * self.nuit)))
            self.painter.drawEllipse(
                centre + QPointF(dx, dy) * rayon, r * rayon, r * rayon
            )

        self._colline(
            [(-0.1, 0.50), (0.16, 0.445), (0.40, 0.500), (0.72, 0.440), (1.1, 0.495)],
            "#9AA9D8",
            "#B4C4DE",
        )
        self._colline(
            [(-0.1, 0.545), (0.25, 0.560), (0.60, 0.520), (1.1, 0.565)],
            "#8DB07A",
            "#A8BE74",
        )

        # Blés mûrs, avec leurs sillons
        self._colline(
            [(-0.1, 0.580), (0.22, 0.600), (0.58, 0.565), (1.1, 0.600)],
            "#F5D877",
            "#E2B84E",
        )
        for i in range(30):
            s = -0.05 + 1.1 * i / 29
            p = self._point(s, 0.594 + 0.012 * math.sin(s * 6 + 2.4))
            self.painter.setPen(
                crayon(translucide(self.lumiere("#C8963A"), 120), self.h * 0.0030)
            )
            self.painter.drawLine(p, self._point(s + (s - 0.5) * 0.12, 0.655))

        # Haie de petits cyprès et mas de pierre
        for i, s in enumerate((0.335, 0.370, 0.520)):
            p, haut = self._point(s, 0.618), self.h * (0.080 - 0.012 * i)
            self.painter.setPen(Qt.PenStyle.NoPen)
            self.painter.setBrush(self.lumiere("#2F5E3C"))
            self.painter.drawEllipse(
                QPointF(p.x(), p.y() - haut / 2), haut * 0.15, haut / 2
            )
            self.painter.setBrush(self.lumiere("#558A4C"))
            self.painter.drawEllipse(
                QPointF(p.x() - haut * 0.05, p.y() - haut * 0.52),
                haut * 0.065,
                haut * 0.40,
            )
        self._maison(0.445, 0.625, 0.056, "#F0D9B0", "#D07A4E", 0.45)

        # Lavande : des rangs qui filent vers l'horizon
        haut_champ, bas_champ = 0.640, 0.745
        champ = QPainterPath(self._point(-0.1, haut_champ))
        champ.lineTo(self._point(1.1, haut_champ))
        champ.lineTo(self._point(1.1, bas_champ))
        champ.lineTo(self._point(-0.1, bas_champ))
        champ.closeSubpath()
        self._remplir(champ, "#A9A878", "#B5A35C")
        for i in range(19):
            u = (i - 9) / 9
            for largeur, couleur, ecart in (
                (1.00, "#6A4FA6", 0.0),
                (0.60, "#9477D0", -0.10),
                (0.22, "#C3ABEE", -0.18),
            ):
                loin, pres = 0.0105 * largeur, 0.0290 * largeur
                a = 0.5 + 0.56 * u + ecart * 0.020
                b = 0.5 + 1.10 * u + ecart * 0.055
                rang = QPainterPath(self._point(a - loin, haut_champ))
                rang.lineTo(self._point(a + loin, haut_champ))
                rang.lineTo(self._point(b + pres, bas_champ))
                rang.lineTo(self._point(b - pres, bas_champ))
                rang.closeSubpath()
                self.painter.fillPath(rang, self.lumiere(couleur))

        self._sol([(-0.1, 0.735), (0.25, 0.722), (0.65, 0.740), (1.1, 0.724)])
        for _ in range(26):
            s, v = self.hasard.random(), self.hasard.uniform(0.755, 0.825)
            tige = self._point(s, v)
            self.painter.setPen(crayon(self.lumiere("#6C8A3C"), self.h * 0.0025))
            self.painter.drawLine(tige, tige + QPointF(0, self.h * 0.012))
            self._pois(s, v, 0.0062, 0.0050, self.lumiere("#E4342C"))
            self._pois(s, v + 0.001, 0.0018, 0.0018, self.lumiere("#3A1418"))

    # 1.6 -- Automne -----------------------------------------------------------

    def _dessiner_automne(self) -> None:
        self._nuage(0.26, 0.23, 0.085)
        self._nuage(0.86, 0.29, 0.065)

        # Oiseaux migrateurs, en V
        tete = self._place_dans_le_ciel(0.10, haut=0.135, bas=0.345)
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

        self._colline(
            [(-0.1, 0.47), (0.22, 0.510), (0.50, 0.445), (0.80, 0.505), (1.1, 0.46)],
            "#B49AB4",
            "#CFAFA8",
        )
        self._colline(
            [(-0.1, 0.555), (0.30, 0.530), (0.64, 0.565), (1.1, 0.525)],
            "#C98A56",
            "#B8743E",
        )

        # Forêt rousse, du fond vers l'avant
        essences = (
            ("#9A3D26", "#B4492B", "#C45935"),
            ("#A55F22", "#C2782E", "#D08B3A"),
            ("#A98134", "#C59A3E", "#D3AE52"),
            ("#66713A", "#7A8542", "#8C9650"),
            ("#84422A", "#9C502E", "#AE6038"),
        )
        arbres = sorted(
            (self.hasard.random() ** 0.8, self.hasard.uniform(-0.03, 1.03))
            for _ in range(130)
        )
        for profondeur, s in arbres:
            crete = 0.545 + 0.013 * math.sin(s * 7)
            self._arbrisseau(
                s,
                crete + 0.082 * profondeur,
                (0.0115 + 0.0070 * profondeur) * self.hasard.uniform(0.85, 1.15),
                *self.hasard.choices(essences, (4, 4, 3, 1, 3))[0],
            )

        # Vigne en rangs sur le coteau
        self._colline(
            [(-0.1, 0.660), (0.30, 0.640), (0.70, 0.668), (1.1, 0.640)],
            "#C9A15C",
            "#B98B45",
        )
        for rang in range(4):
            v = 0.672 + 0.020 * rang
            for i in range(30):
                s = -0.02 + 1.04 * i / 29 + 0.010 * (rang % 2)
                y = v + 0.012 * math.sin(s * 5.2 + 0.4)
                couleur = ("#A8442A", "#C97A2E", "#8E7B2E")[(i + rang) % 3]
                self._pois(s, y, 0.0092, 0.0072, self.lumiere(couleur))
                self._pois(
                    s - 0.004,
                    y - 0.003,
                    0.0050,
                    0.0036,
                    self.lumiere(melanger(couleur, "#FFD98A", 0.45)),
                )

        self._sol([(-0.1, 0.752), (0.30, 0.738), (0.68, 0.756), (1.1, 0.740)])

        # Feuilles tombées, citrouilles et champignons
        self._fleurs(70, ("#D9562B", "#F0A03C", "#B5421F", "#F5C95A"), 0.0052)
        for s, v, taille in ((0.435, 0.798, 0.0185), (0.468, 0.806, 0.0135)):
            p = self._point(s, v)
            for dx, large, couleur in (
                (-0.55, 0.52, "#D8641C"),
                (0.55, 0.52, "#B94E14"),
                (0.0, 0.62, "#F08A2C"),
            ):
                self.painter.setPen(Qt.PenStyle.NoPen)
                self.painter.setBrush(self.lumiere(couleur))
                self.painter.drawEllipse(
                    p + QPointF(dx * taille * self.h, 0),
                    large * taille * self.h,
                    0.72 * taille * self.h,
                )
            self.painter.setPen(crayon(self.lumiere("#5F7A34"), self.h * 0.0050))
            self.painter.drawLine(
                p - QPointF(0, 0.70 * taille * self.h),
                p + QPointF(0.3 * taille * self.h, -1.15 * taille * self.h),
            )


def dessiner_paysages(painter: QPainter, trace: Trace, palette: dict) -> None:
    """Dessine les paysages de toutes les saisons traversées par la route."""

    for etape in trace.etapes:
        _Paysage(painter, trace, etape, palette).dessiner()
