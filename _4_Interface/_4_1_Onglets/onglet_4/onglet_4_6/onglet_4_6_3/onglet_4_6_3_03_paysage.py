################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_6/onglet_4_6_3                   #
# Onglet 4.6.3.3 – Base commune aux paysages des saisons                       #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import math
import random
from collections.abc import Iterator
from contextlib import contextmanager

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QLinearGradient, QPainter, QPainterPath

from _0_Utilitaires._0_02_couleurs import avec_alpha, melanger
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_2.onglet_4_6_2_2_lumiere import (
    LumiereGardee,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_3.onglet_4_6_3_02_trace import (
    Etape,
    Trace,
)
from _4_Interface._4_3_Dessins._4_3_0_outils import courbe, crayon

# Les arbres d'une saison entière se dressent vers 0,25, 0,55 et 0,85 : le
# décor place ses détails entre eux.


# 1 -- Paysage d'une saison ----------------------------------------------------


class Paysage:
    """
    Paysage d'une saison entière, dont on ne voit parfois que quelques mois.

    Les abscisses vont de 0 à 1 le long de la saison, les hauteurs de 0 à 1 du
    haut au bas de la carte. Les tailles sont en parts de la hauteur.
    """

    # Couleurs du ciel en plein jour, de haut en bas, et du sol
    CIEL = ("#8FD0F2", "#EAF8F4")
    SOL = ("#9CD465", "#5FA544")

    # Le décor déborde un peu de la saison : l'entrée du chemin est plus large
    DEBUT, FIN = -0.26, 1.10

    def __init__(
        self, painter: QPainter, trace: Trace, etape: Etape, palette: dict
    ) -> None:
        self.painter = painter
        self.trace = trace
        self.etape = etape
        self.h = trace.rect.height()
        self.nuit = palette["nuit"]
        self.palette = palette
        self.lumiere = LumiereGardee(palette)
        self.hasard = random.Random(etape.saison)

    # 1.1 -- Outils ------------------------------------------------------------

    def _point(self, s: float, v: float) -> QPointF:
        """Point du panneau, d'après sa place dans la saison et sa hauteur."""
        return QPointF(
            self.etape.origine + s * self.etape.largeur,
            self.trace.y(v),
        )

    def _place_dans_le_ciel(self, demi: float, haut: float, bas: float) -> QPointF:
        """
        Centre d'un élément du ciel, au milieu de ce qu'on voit de la saison.

        demi : sa demi-largeur ; haut : sa hauteur habituelle ; bas : celle qu'il
        prend si l'enseigne du total le cachait.
        """

        x = (self.etape.gauche + self.etape.droite) / 2
        planche = self.trace.enseigne
        cache = planche.left() - demi * self.h < x < planche.right() + demi * self.h
        return QPointF(x, self.trace.y(bas if cache else haut))

    def _au_hasard(self) -> float:
        """Abscisse quelconque dans la saison."""

        return self.hasard.uniform(self.DEBUT, self.FIN)

    def _entiere(self, s: float, demi: float) -> float:
        """
        Abscisse d'une plante, pour qu'une limite de saison ne la coupe jamais.

        Une plante à cheval sur la limite est décalée du bon côté, ou cachée si
        elle en est trop près. demi : sa demi-largeur.
        """

        x, demi = self._point(s, 0).x(), demi * self.h + self.trace.epaisseur_limite
        gauche, droite = self.etape.gauche, self.etape.droite
        if gauche + demi / 2 <= x <= droite - demi / 2:
            x = max(gauche + demi, min(droite - demi, x))
        elif x < (gauche + droite) / 2:
            x = min(x, gauche - demi)
        else:
            x = max(x, droite + demi)
        return (x - self.etape.origine) / self.etape.largeur

    def _semer(
        self, haut: float, demi: float, pied: float, profondeur: float | None = None
    ) -> tuple[float, float]:
        """
        Place d'une fleur ou d'une herbe, au hasard entre une hauteur et le chemin.

        pied : ce qui dépasse sous elle, et que le chemin ne doit pas couvrir ;
        profondeur : 0 au loin, 1 au bord du chemin.
        """

        s = self._entiere(self._au_hasard(), demi)
        if profondeur is None:
            profondeur = self.hasard.random()
        bord = self.trace.y_bord_du_chemin(self._point(s, 0).x())
        bas = (bord - self.trace.rect.top()) / self.h - pied
        return s, haut + (bas - haut) * profondeur

    @contextmanager
    def _repere(
        self, s: float, v: float, taille: float, miroir: bool = False
    ) -> Iterator[None]:
        """Repère d'un objet posé en (0, 0), où 1 vaut sa taille."""

        self.painter.save()
        self.painter.translate(self._point(s, v))
        cote = taille * self.h
        self.painter.scale(-cote if miroir else cote, cote)
        self.painter.setPen(Qt.PenStyle.NoPen)
        yield
        self.painter.restore()

    def _ovale(self, x: float, y: float, rx: float, ry: float, couleur) -> None:
        """Ovale dans le repère d'un objet."""

        self.painter.setPen(Qt.PenStyle.NoPen)
        self.painter.setBrush(self.lumiere(couleur))
        self.painter.drawEllipse(QPointF(x, y), rx, ry)

    def _forme(self, couleur, *points: tuple) -> None:
        """Polygone dans le repère d'un objet."""

        forme = QPainterPath(QPointF(*points[0]))
        for point in points[1:]:
            forme.lineTo(*point)
        forme.closeSubpath()
        self.painter.fillPath(forme, self.lumiere(couleur))

    def _souple(self, couleur, *points: tuple) -> None:
        """Forme aux bords arrondis dans le repère d'un objet."""

        self.painter.fillPath(courbe(list(points), True), self.lumiere(couleur))

    def _trait(self, couleur, epaisseur: float, *points: tuple) -> None:
        """Ligne souple dans le repère d'un objet."""

        self.painter.setBrush(Qt.BrushStyle.NoBrush)
        self.painter.setPen(crayon(self.lumiere(couleur), epaisseur))
        self.painter.drawPath(courbe(list(points)))
        self.painter.setPen(Qt.PenStyle.NoPen)

    def _vitre(self) -> QColor:
        """Couleur d'une fenêtre, qui s'allume la nuit."""

        return melanger(self.lumiere("#5A6A86"), "#FFD776", self.nuit)

    def _touffe(
        self, s: float, v: float, taille: float, *teintes: str, brins: int = 6
    ) -> None:
        """Touffe d'herbes, dont les brins s'ouvrent en éventail."""

        with self._repere(self._entiere(s, taille * 0.70), v, taille):
            for i in range(brins):
                u = (i + 0.5) / brins * 2 - 1 + self.hasard.uniform(-0.12, 0.12)
                haut = (1 - 0.42 * abs(u)) * self.hasard.uniform(0.75, 1.0)
                brin = QPainterPath(QPointF(u * 0.16 - 0.045, 0.04))
                brin.quadTo(u * 0.20 - 0.02, -haut * 0.55, u * 0.62, -haut)
                brin.quadTo(u * 0.26 + 0.05, -haut * 0.50, u * 0.16 + 0.045, 0.04)
                self.painter.fillPath(brin, self.lumiere(teintes[i % len(teintes)]))

    def _barriere(
        self, debut: float, fin: float, v: float, haut: float, bois: str, neige: bool
    ) -> None:
        """Barrière de bois, posée sur le sol, entre deux abscisses."""

        sombre = melanger(bois, "#2A1C14", 0.30).name()
        n = max(2, round((fin - debut) * self.etape.largeur / (haut * self.h * 0.95)))
        with self._repere(0, v, haut):
            ecart = (fin - debut) * self.etape.largeur / (haut * self.h) / n
            depart = debut * self.etape.largeur / (haut * self.h)
            poteaux = [
                (depart + i * ecart, 0.05 * math.sin(i * 1.9)) for i in range(n + 1)
            ]
            for hauteur in (0.72, 0.36):
                for (x0, y0), (x1, y1) in zip(poteaux, poteaux[1:]):
                    self._trait(sombre, 0.125, (x0, y0 - hauteur), (x1, y1 - hauteur))
                    self._trait(
                        bois,
                        0.080,
                        (x0, y0 - hauteur - 0.02),
                        (x1, y1 - hauteur - 0.02),
                    )
                    if neige:
                        self._trait(
                            "#FFFFFF",
                            0.075,
                            (x0 + 0.06, y0 - hauteur - 0.085),
                            (x1 - 0.06, y1 - hauteur - 0.085),
                        )
            for x, y in poteaux:
                self._trait(sombre, 0.165, (x, y), (x, y - 0.95))
                self._trait(bois, 0.095, (x - 0.025, y), (x - 0.025, y - 0.95))
                if neige:
                    self._ovale(x, y - 1.03, 0.125, 0.075, "#FFFFFF")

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

    def _ligne(self, couleur, epaisseur: float, *points: tuple) -> None:
        """Ligne souple, dont les points sont donnés dans le paysage."""

        places = [self._point(s, v) for s, v in points]
        self.painter.setBrush(Qt.BrushStyle.NoBrush)
        self.painter.setPen(crayon(couleur, epaisseur * self.h))
        self.painter.drawPath(courbe([(p.x(), p.y()) for p in places]))
        self.painter.setPen(Qt.PenStyle.NoPen)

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

        vitre = self._vitre()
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

    def _limiter(self) -> QRectF:
        """Limite le dessin à l'étape, dont le cadre est renvoyé."""

        gauche, largeur = self.etape.cadre
        cadre = QRectF(gauche, self.trace.rect.top(), largeur, self.trace.rect.height())
        self.painter.setClipRect(cadre, Qt.ClipOperation.IntersectClip)
        return cadre

    def dessiner_fond(self) -> None:
        """Dessine tout ce qui est derrière les arbres."""

        self.painter.save()
        cadre = self._limiter()

        # La nuit, à l'aube et au crépuscule, l'heure compte plus que la saison
        part = 0.30 + 0.62 * self.palette["jour"]
        haut, bas = self.CIEL
        ciel = QLinearGradient(0, cadre.top(), 0, self.trace.y(0.62))
        ciel.setColorAt(
            0.0, melanger(self.palette["ciel_haut"], self.lumiere(haut), part)
        )
        ciel.setColorAt(
            1.0, melanger(self.palette["ciel_bas"], self.lumiere(bas), part)
        )
        self.painter.fillRect(cadre, ciel)
        self._dessiner_etoiles()
        self._fond()
        self.painter.restore()

    def dessiner_premier_plan(self) -> None:
        """Dessine ce qui pousse devant le chemin."""

        self.painter.save()
        self._limiter()
        self._premier_plan()
        self.painter.restore()

    def _fond(self) -> None:
        raise NotImplementedError

    def _premier_plan(self) -> None:
        raise NotImplementedError

    def _dessiner_etoiles(self) -> None:
        """Dessine les étoiles, quand il fait nuit."""

        if self.nuit <= 0.05:
            return
        for _ in range(28):
            cote = self.hasard.uniform(0.0016, 0.0042)
            self._pois(
                self._au_hasard(),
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
            degrade.setColorAt(0.0, avec_alpha(couleur, 235))
            degrade.setColorAt(1.0, avec_alpha(couleur, 120))
            self.painter.setPen(Qt.PenStyle.NoPen)
            self.painter.setBrush(degrade)
            self.painter.drawEllipse(
                centre, r * taille * self.h * 1.25, r * taille * self.h * 0.72
            )

    def _sol(self, points: list) -> None:
        """Dernier plan, sur lequel poussent les arbres du bord de la route."""

        self._colline(points, *self.SOL, bas=1.02)

    def _fleurs(self, n: int, couleurs: tuple, taille: float = 0.0042) -> None:
        """Sème des fleurs ou des feuilles, plus grandes vers l'avant."""

        for _ in range(n):
            profondeur = self.hasard.random() ** 0.7
            cote = taille * (0.55 + 0.65 * profondeur)
            self._pois(
                *self._semer(0.690, cote, cote, profondeur),
                cote,
                cote * 0.85,
                self.lumiere(self.hasard.choice(couleurs)),
            )
