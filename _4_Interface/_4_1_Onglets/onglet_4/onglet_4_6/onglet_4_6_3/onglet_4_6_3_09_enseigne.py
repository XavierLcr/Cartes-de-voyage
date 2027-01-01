################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_6/onglet_4_6_3                   #
# Onglet 4.6.3.9 – Enseigne de bois du total                                   #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import math
import random

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QFont, QLinearGradient, QPainter, QPainterPath

from _0_Utilitaires._0_02_couleurs import avec_alpha, melanger
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_2.onglet_4_6_2_2_lumiere import (
    Lumiere,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_3.onglet_4_6_3_02_trace import (
    Trace,
)
from _4_Interface._4_3_Dessins._4_3_0_outils import courbe, crayon, ruban
from _4_Interface._4_3_Dessins._4_3_4_Transports._4_3_4_7_voilier import (
    _forme_texte,
    ecrire_dans,
)

# Ce qui grimpe sur le poteau à la saison où commence le chemin : feuilles, de
# l'ombre à la lumière, puis fleurs ou baies et leur cœur
_GRIMPANTES = {
    "hiver": (("#1E5A3C", "#2F7A50", "#5FA372"), "#D2302E", "#FFB9A8"),
    "printemps": (("#3E7F38", "#62A64A", "#9BD06C"), "#F48FB1", "#FFF0B8"),
    "ete": (("#3F7A34", "#5E9A40", "#9CC25A"), "#E0559A", "#FFE9A0"),
    "automne": (("#8E2C22", "#C4472A", "#EE8A3C"), "#5B3A78", "#A98AC8"),
}


# 1 -- Enseigne ----------------------------------------------------------------


class Enseigne:
    """
    Enseigne de bois à l'entrée du chemin, suspendue à une branche.

    La grande planche porte le total, la petite la période. Une plante grimpe
    sur le poteau et un rouge-gorge s'est posé sur la branche.
    """

    BOIS = ("#8A5A34", "#C08A54", "#DDAE74")
    GRAVURE = "#43240F"
    POLICE = "Palatino Linotype"

    # Hauteurs des planches du total : la dernière, plus haute, porte le titre
    PLANCHES = (0.31, 0.31, 0.38)

    def __init__(self, painter: QPainter, trace: Trace, palette: dict) -> None:
        self.painter = painter
        self.trace = trace
        self.h = trace.rect.height()
        self.lumiere = Lumiere(palette)
        self.saison = trace.etapes[0].saison
        self.hasard = random.Random(12)

    def dessiner(self, nombre: str, lignes: tuple[str, str]) -> None:
        """
        Dessine l'enseigne.

        nombre : total des jours ; lignes : ce qu'il compte, puis la période.
        """

        h, grande = self.h, self.trace.enseigne
        petite = QRectF(0, 0, grande.width() * 0.82, h * 0.062)
        petite.moveCenter(QPointF(grande.center().x(), grande.bottom() + h * 0.045))

        x = self.trace.rect.left() + h * 0.052
        self._poteau(x, grande.right() + h * 0.030)

        # Cordes, planches et textes gravés
        branche = self.trace.y(0.078)
        for part in (0.14, 0.86):
            haut = grande.left() + grande.width() * part
            self._corde(QPointF(haut, branche), QPointF(haut, grande.top() + h * 0.012))
            haut = petite.left() + petite.width() * part
            self._corde(
                QPointF(haut, grande.bottom() - h * 0.010),
                QPointF(haut, petite.top() + h * 0.010),
            )
        self._planches(grande, self.PLANCHES)
        self._planches(petite, (1.0,))
        self._textes(grande, petite, nombre, lignes)

        self._grimpante(x, grande)
        self._rouge_gorge(QPointF(grande.right() + h * 0.004, branche - h * 0.006))

    # 1.1 -- Bois et cordes ----------------------------------------------------

    def _tronc(self, points: list, largeurs: list) -> None:
        """Branche ou poteau d'écorce, éclairé par la gauche et le dessus."""

        # Des points rapprochés, pour que les bouts restent francs
        chemin, n = courbe(points), 24
        places = [chemin.pointAtPercent(i / n) for i in range(n + 1)]
        points = [(p.x(), p.y()) for p in places]
        largeurs = [
            largeurs[int(t)]
            + (largeurs[min(int(t) + 1, len(largeurs) - 1)] - largeurs[int(t)])
            * (t - int(t))
            for t in (i / n * (len(largeurs) - 1) for i in range(n + 1))
        ]

        sombre, moyen, clair = (
            self.lumiere(c) for c in ("#54392A", "#7C583F", "#A98261")
        )
        self.painter.setPen(Qt.PenStyle.NoPen)
        self.painter.fillPath(ruban(points, largeurs), sombre)
        for ecart, part, couleur in ((0.12, 0.70, moyen), (0.26, 0.26, clair)):
            self.painter.fillPath(
                ruban(
                    [
                        (x - ecart * e, y - ecart * e)
                        for (x, y), e in zip(points, largeurs, strict=True)
                    ],
                    [part * e for e in largeurs],
                ),
                couleur,
            )

    def _poteau(self, x: float, bout: float) -> None:
        """Poteau planté devant le chemin, et branche qui porte l'enseigne."""

        h, y = self.h, self.trace.y
        self.painter.setPen(Qt.PenStyle.NoPen)
        self.painter.setBrush(QColor(12, 24, 48, 50))
        self.painter.drawEllipse(QPointF(x + h * 0.022, y(0.968)), h * 0.052, h * 0.010)

        # Équerre, branche, puis poteau
        self._tronc(
            [(x, y(0.190)), (x + h * 0.030, y(0.135)), (x + h * 0.068, y(0.086))],
            [h * 0.013, h * 0.012, h * 0.011],
        )
        large = bout - x
        self._tronc(
            [
                (x - h * 0.030, y(0.086)),
                (x + large * 0.30, y(0.076)),
                (x + large * 0.68, y(0.081)),
                (bout, y(0.070)),
            ],
            [h * 0.017, h * 0.019, h * 0.016, h * 0.009],
        )
        self._tronc(
            [
                (x + h * 0.003, y(0.962)),
                (x, y(0.70)),
                (x + h * 0.003, y(0.38)),
                (x - h * 0.001, y(0.034)),
            ],
            [h * 0.029, h * 0.023, h * 0.022, h * 0.019],
        )
        self.painter.setPen(Qt.PenStyle.NoPen)
        self.painter.setBrush(self.lumiere("#C9A27A"))
        self.painter.drawEllipse(
            QPointF(x - h * 0.001, y(0.034)), h * 0.0095, h * 0.005
        )

        # Ligature de la branche, nœuds du bois et pierres du pied
        self.painter.setPen(crayon(self.lumiere("#E2CDA0"), h * 0.0042))
        for i in range(4):
            haut = y(0.074 + 0.0055 * i)
            self.painter.drawLine(
                QPointF(x - h * 0.011, haut + h * 0.004), QPointF(x + h * 0.011, haut)
            )
        self.painter.setPen(
            crayon(avec_alpha(self.lumiere("#3E281C"), 170), h * 0.0024)
        )
        for i in range(17):
            haut = y(0.40 + 0.032 * i)
            cote = h * self.hasard.uniform(-0.007, 0.006)
            self.painter.drawLine(
                QPointF(x + cote, haut),
                QPointF(x + cote, haut + h * self.hasard.uniform(0.008, 0.020)),
            )
        self.painter.setPen(Qt.PenStyle.NoPen)
        for dx, r, couleur in (
            (-0.024, 0.0140, "#9AA3B0"),
            (0.024, 0.0150, "#868F9E"),
            (0.002, 0.0165, "#B4BCC8"),
        ):
            centre = QPointF(x + dx * h, y(0.963))
            self.painter.setBrush(self.lumiere(melanger(couleur, "#2A3246", 0.35)))
            self.painter.drawEllipse(centre, r * h * 1.1, r * h * 0.78)
            self.painter.setBrush(self.lumiere(couleur))
            self.painter.drawEllipse(
                centre - QPointF(0.0018, 0.0024) * h, r * h * 0.92, r * h * 0.58
            )

    def _corde(self, haut: QPointF, bas: QPointF) -> None:
        """Corde tressée, nouée en haut."""

        self.painter.setPen(crayon(self.lumiere("#8E6E42"), self.h * 0.0062))
        self.painter.drawLine(haut, bas)
        pointille = crayon(self.lumiere("#E9D2A0"), self.h * 0.0036)
        pointille.setDashPattern([1.2, 1.5])
        self.painter.setPen(pointille)
        self.painter.drawLine(haut, bas)
        self.painter.setPen(Qt.PenStyle.NoPen)

    def _planches(self, cadre: QRectF, hauteurs: tuple) -> None:
        """
        Planches assemblées : bouts irréguliers, veines, nœuds et clous.

        hauteurs : celles des planches, en parts de celle du cadre.
        """

        painter, h, hasard = self.painter, self.h, self.hasard
        eclairer = self.lumiere.toile
        n = len(hauteurs)
        joints = [
            cadre.top() + cadre.height() * sum(hauteurs[:i]) for i in range(n + 1)
        ]
        sombre, moyen, clair = self.BOIS

        def contour(i: int) -> QPainterPath:
            y0, y1 = joints[i], joints[i + 1]
            a, b = (h * hasard.uniform(-0.007, 0.007) for _ in range(2))
            points = [
                (cadre.left() + a, y0 + h * 0.003),
                (cadre.left() + a - h * 0.004, (y0 + y1) / 2),
                (cadre.left() + a + h * 0.002, y1 - h * 0.003),
                (cadre.left() + a + h * 0.009, y1),
                (cadre.center().x(), y1 + h * hasard.uniform(-0.0014, 0.0014)),
                (cadre.right() + b - h * 0.009, y1),
                (cadre.right() + b, y1 - h * 0.004),
                (cadre.right() + b + h * 0.004, (y0 + y1) / 2),
                (cadre.right() + b - h * 0.001, y0 + h * 0.003),
                (cadre.right() + b - h * 0.009, y0),
                (cadre.center().x(), y0 + h * hasard.uniform(-0.0014, 0.0014)),
                (cadre.left() + a + h * 0.009, y0),
            ]
            return courbe(points, fermee=True)

        formes = [contour(i) for i in range(n)]
        for forme in formes:
            painter.fillPath(
                forme.translated(h * 0.004, h * 0.008), QColor(12, 24, 48, 55)
            )

        for i, forme in enumerate(formes):
            y0, haut = joints[i], joints[i + 1] - joints[i]
            painter.fillPath(forme.translated(0, h * 0.0030), eclairer(sombre))
            teinte = melanger(moyen, clair, (0.30, 0.62, 0.42)[i % 3])
            bois = QLinearGradient(0, y0, 0, y0 + haut)
            bois.setColorAt(0.0, eclairer(melanger(teinte, "#FFE7BC", 0.34)))
            bois.setColorAt(0.25, eclairer(teinte))
            bois.setColorAt(1.0, eclairer(melanger(teinte, sombre, 0.30)))
            painter.fillPath(forme, bois)

            # Veines, qui contournent un nœud
            painter.save()
            painter.setClipPath(forme, Qt.ClipOperation.IntersectClip)
            # Le nœud reste au bord : au milieu, il se mêlerait au texte
            x_noeud = cadre.left() + cadre.width() * hasard.choice((0.17, 0.83))
            y_noeud = y0 + haut * hasard.uniform(0.35, 0.65)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            for k in range(5):
                y = y0 + haut * (k + 0.6) / 5
                veine = []
                for j in range(15):
                    x = cadre.left() - h * 0.01 + (cadre.width() + h * 0.02) * j / 14
                    proche = math.exp(-(((x - x_noeud) / (h * 0.030)) ** 2))
                    proche *= i < n - 1
                    sens = 1 if y > y_noeud else -1
                    veine.append(
                        (
                            x,
                            y
                            + sens * proche * h * 0.0055
                            + h * 0.0014 * math.sin(j * 0.9 + k * 2 + i),
                        )
                    )
                painter.setPen(
                    crayon(
                        avec_alpha(eclairer(sombre), 62 if k % 2 else 95), h * 0.0022
                    )
                )
                painter.drawPath(courbe(veine))
            painter.setPen(Qt.PenStyle.NoPen)
            if i < n - 1:
                for r, couleur, alpha in ((1.0, sombre, 120), (0.55, "#5A361E", 170)):
                    painter.setBrush(avec_alpha(eclairer(couleur), alpha))
                    painter.drawEllipse(
                        QPointF(x_noeud, y_noeud), h * 0.0085 * r, h * 0.0052 * r
                    )
            painter.restore()

            # Clous
            for x in (cadre.left() + h * 0.014, cadre.right() - h * 0.014):
                centre = QPointF(x, y0 + haut * 0.5)
                painter.setBrush(eclairer("#4A3A34"))
                painter.drawEllipse(centre, h * 0.0040, h * 0.0040)
                painter.setBrush(avec_alpha("#FFFFFF", 120))
                painter.drawEllipse(
                    centre - QPointF(0.0012, 0.0012) * h, h * 0.0013, h * 0.0013
                )

        if self.saison == "hiver":
            # Neige posée sur la planche du haut
            y0, points = cadre.top(), []
            for j in range(11):
                x = cadre.left() + h * 0.006 + (cadre.width() - h * 0.012) * j / 10
                epais = 0.0 if j in (0, 10) else hasard.uniform(0.006, 0.012)
                points.append((x, y0 - epais * h))
            points += [
                (x, y0 + h * hasard.uniform(0.001, 0.0065)) for x, _ in reversed(points)
            ]
            painter.fillPath(courbe(points, fermee=True), eclairer("#FFFFFF"))

    # 1.2 -- Textes ------------------------------------------------------------

    def _graver(self, zone: QRectF, texte: str, graisse: QFont.Weight) -> None:
        """Texte gravé dans le bois : un filet clair en dessous donne le creux."""

        clair = avec_alpha(self.lumiere.toile("#FFE9C4"), 150)
        for decalage, couleur in (
            (self.h * 0.0032, clair),
            (0.0, self.lumiere(self.GRAVURE)),
        ):
            ecrire_dans(
                self.painter,
                zone.translated(0, decalage),
                texte,
                couleur,
                famille=self.POLICE,
                graisse=graisse,
            )

    def _textes(
        self, grande: QRectF, petite: QRectF, nombre: str, lignes: tuple[str, str]
    ) -> None:
        """Écrit le nombre de jours et sa légende sur l'enseigne."""

        h = self.h
        utile = grande.adjusted(h * 0.032, 0, -h * 0.032, 0)
        gras = QFont.Weight.Bold
        self._graver(
            QRectF(
                utile.left(),
                grande.top() + grande.height() * 0.085,
                utile.width(),
                grande.height() * 0.46,
            ),
            nombre,
            gras,
        )
        titre = QRectF(
            utile.left(),
            grande.top() + grande.height() * 0.685,
            utile.width(),
            grande.height() * 0.245,
        )
        self._graver(titre, lignes[0], gras)

        # La période reste plus petite que le titre, même traduite
        cadres = [_forme_texte(ligne, self.POLICE, gras)[1] for ligne in lignes]
        echelle = min(
            titre.width() / max(1.0, cadres[0].width()),
            titre.height() / max(1.0, cadres[0].height()),
        )
        zone = petite.adjusted(h * 0.032, 0, -h * 0.032, 0)
        haut = min(petite.height() * 0.66, cadres[1].height() * echelle * 0.88)
        self._graver(
            QRectF(zone.left(), zone.center().y() - haut / 2, zone.width(), haut),
            lignes[1],
            gras,
        )

    # 1.3 -- Plante et oiseau --------------------------------------------------

    def _grimpante(self, x: float, planche: QRectF) -> None:
        """Plante qui s'enroule sur le poteau et court sur la branche."""

        painter, h, y, hasard = self.painter, self.h, self.trace.y, self.hasard
        feuilles, fleur, coeur = _GRIMPANTES[self.saison]

        # Tige autour du poteau, puis le long de la branche
        tige = [
            (x + h * 0.0125 * math.sin(i * 0.95), y(0.955 - 0.0315 * i))
            for i in range(28)
        ]
        bout = planche.left() + planche.width() * 0.62
        suite = [
            (x + (bout - x) * t, y(0.079) + h * 0.007 * math.sin(9 * t))
            for t in (0.15, 0.35, 0.55, 0.78, 1.0)
        ]
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(crayon(self.lumiere("#5C4630"), h * 0.0038))
        painter.drawPath(courbe(tige + suite))
        painter.setPen(Qt.PenStyle.NoPen)

        def feuillage(px: float, py: float, taille: float) -> None:
            painter.save()
            painter.translate(px, py)
            painter.rotate(hasard.uniform(0, 360))
            sombre, clair = hasard.choice(((0, 1), (1, 2), (0, 1)))
            painter.setBrush(self.lumiere(feuilles[sombre]))
            painter.drawEllipse(QPointF(taille * 0.62, 0), taille * 0.72, taille * 0.44)
            painter.setBrush(self.lumiere(feuilles[clair]))
            painter.drawEllipse(
                QPointF(taille * 0.60, -taille * 0.08), taille * 0.54, taille * 0.24
            )
            painter.restore()

        # Feuilles plus serrées au pied et sous la branche que sur le poteau
        chemin = courbe(tige + suite)
        for i in range(120):
            t = hasard.random()
            if 0.12 < t < 0.60 and hasard.random() < 0.45:
                continue
            p = chemin.pointAtPercent(t)
            feuillage(
                p.x() + h * hasard.gauss(0, 0.0065),
                p.y() + h * hasard.gauss(0, 0.0050),
                h * hasard.uniform(0.0085, 0.0145),
            )

        for t in (0.03, 0.10, 0.22, 0.38, 0.52, 0.66, 0.73, 0.79, 0.85, 0.91, 0.97):
            p = chemin.pointAtPercent(t) + QPointF(
                h * hasard.uniform(-0.009, 0.009), h * hasard.uniform(-0.006, 0.006)
            )
            if self.saison in ("hiver", "automne"):
                # Baies, par trois
                for dx, dy in ((-0.0045, 0.0), (0.0045, 0.001), (0.0, -0.0060)):
                    centre = p + QPointF(dx, dy) * h
                    painter.setBrush(self.lumiere(fleur))
                    painter.drawEllipse(centre, h * 0.0048, h * 0.0048)
                    painter.setBrush(self.lumiere(coeur))
                    painter.drawEllipse(
                        centre - QPointF(0.0015, 0.0015) * h, h * 0.0014, h * 0.0014
                    )
                continue
            for k in range(5):
                tour = math.tau * k / 5
                painter.setBrush(
                    self.lumiere(fleur if k % 2 else melanger(fleur, "#FFFFFF", 0.28))
                )
                painter.drawEllipse(
                    p + QPointF(math.cos(tour), math.sin(tour)) * h * 0.0062,
                    h * 0.0056,
                    h * 0.0056,
                )
            painter.setBrush(self.lumiere(coeur))
            painter.drawEllipse(p, h * 0.0036, h * 0.0036)

    def _rouge_gorge(self, pied: QPointF) -> None:
        """Rouge-gorge posé au bout de la branche, tourné vers le chemin."""

        painter, eclairer = self.painter, self.lumiere
        painter.save()
        painter.translate(pied)
        painter.scale(self.h * 0.054, self.h * 0.054)
        painter.setPen(crayon(eclairer("#5A4438"), 0.045))
        for x in (-0.06, 0.08):
            painter.drawLine(QPointF(x, -0.16), QPointF(x + 0.02, 0.02))
        painter.setPen(Qt.PenStyle.NoPen)

        for couleur, points in (
            (
                "#6E5340",
                [(-0.30, -0.30), (-0.70, -0.10), (-0.66, -0.01), (-0.24, -0.18)],
            ),
            (
                "#8A6A50",
                [
                    (-0.40, -0.30),
                    (-0.16, -0.62),
                    (0.18, -0.80),
                    (0.36, -0.52),
                    (0.26, -0.22),
                    (-0.06, -0.10),
                ],
            ),
            ("#F6EEE4", [(-0.12, -0.14), (0.14, -0.34), (0.32, -0.30), (0.20, -0.14)]),
            (
                "#EC6B2D",
                [
                    (0.06, -0.40),
                    (0.14, -0.74),
                    (0.34, -0.78),
                    (0.40, -0.48),
                    (0.24, -0.28),
                ],
            ),
            (
                "#6E5340",
                [(-0.42, -0.26), (-0.22, -0.52), (0.04, -0.46), (-0.08, -0.24)],
            ),
        ):
            painter.fillPath(courbe(points, fermee=True), eclairer(couleur))
        painter.setBrush(eclairer("#8A6A50"))
        painter.drawEllipse(QPointF(0.20, -0.80), 0.215, 0.190)
        painter.setBrush(eclairer("#EC6B2D"))
        painter.drawEllipse(QPointF(0.285, -0.745), 0.140, 0.130)
        bec = QPainterPath(QPointF(0.40, -0.83))
        bec.lineTo(0.56, -0.775)
        bec.lineTo(0.40, -0.735)
        painter.fillPath(bec, eclairer("#4A3A34"))
        painter.setBrush(eclairer("#221A1A"))
        painter.drawEllipse(QPointF(0.255, -0.845), 0.040, 0.042)
        painter.setBrush(QColor(255, 255, 255, 220))
        painter.drawEllipse(QPointF(0.267, -0.857), 0.013, 0.013)
        painter.restore()
