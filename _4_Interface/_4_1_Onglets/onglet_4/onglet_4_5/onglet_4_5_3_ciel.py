################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_5                                #
# Onglet 4.5.3 – Ciel, étages, nuages et oiseaux                               #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import math
import random

from PyQt6.QtCore import QPointF, QRectF, QSizeF, Qt
from PyQt6.QtGui import QColor, QFont, QLinearGradient, QPainter, QPainterPath

from _0_Utilitaires._0_2_fonctions_graphiques import dessiner_image_mobile
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_5.onglet_4_5_1_calculs import (
    LIMITES_KM,
    PARTS_ETAGES,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_5.onglet_4_5_2_cadre import (
    Cadre,
    Images,
)
from _4_Interface._4_3_Dessins._4_3_2_Mer._4_3_2_00_outils import (
    courbe,
    crayon,
    melanger,
    translucide,
)
from _4_Interface._4_3_Dessins._4_3_6_Paysages._4_3_6_1_campagne import (
    _dessiner_nuage,
)

# Ciel en plein jour, du sommet à l'horizon : place et couleur
CIEL = ((0.0, "#3E83CC"), (0.30, "#6CB1E8"), (0.68, "#A9DAF3"), (1.0, "#EAF6F6"))

# Lointains, du plus éloigné au plus proche : hauteur au-dessus des champs, relief,
# couleurs du haut et du bas
LOINTAINS = (
    (46, 13, 2.2, "#9DBFDC", "#C3DBE6"),
    (28, 9, 3.4, "#8DB7B4", "#B2D2BC"),
    (13, 6, 5.1, "#7FB07E", "#A3C98A"),
)

# Nuages : place dans la largeur, altitude, largeur et vitesse en pixels par seconde
NUAGES = (
    (0.06, 0.64, 118, 3.2),
    (0.30, 0.74, 84, 2.3),
    (0.47, 0.60, 142, 3.8),
    (0.70, 0.71, 104, 2.7),
    (0.88, 0.58, 92, 3.4),
    (0.18, 0.93, 70, 1.4),
    (0.62, 0.95, 86, 1.6),
)


# 1 -- Décor immobile ----------------------------------------------------------


def dessiner_ciel(painter: QPainter, cadre: Cadre, images: Images) -> None:
    """Dessine le ciel et les collines lointaines."""

    palette, lumiere, rect, u = images.palette, images.lumiere, cadre.rect, cadre.u

    # -- Dégradé, de l'horizon au ciel profond ---------------------------------
    # La nuit, à l'aube et au crépuscule, l'heure compte plus que l'altitude
    part = 0.92 * palette["jour"]
    ciel = QLinearGradient(0, rect.top(), 0, cadre.y_horizon)
    for place, couleur in CIEL:
        heure = melanger(palette["ciel_haut"], palette["ciel_bas"], place)
        ciel.setColorAt(place, melanger(heure, couleur, part))
    painter.fillPath(cadre.contour, ciel)

    _dessiner_etoiles(painter, cadre, palette["nuit"])

    # -- Collines, adoucies par la distance ------------------------------------
    hasard = random.Random(5)
    for hauteur, relief, ondes, haut, bas in LOINTAINS:
        depart, n = hasard.uniform(0, 6), 26
        crete = []
        for i in range(n + 1):
            t = i / n
            bosse = math.sin(ondes * 2.1 * t + depart)
            bosse += 0.45 * math.sin(ondes * 5.3 * t + 2 * depart)
            crete.append(
                (
                    rect.left() + t * rect.width(),
                    cadre.y_horizon - (hauteur * 0.62 + relief * bosse) * u,
                )
            )
        chemin = courbe(crete)
        chemin.lineTo(rect.right(), cadre.y_horizon + 12 * u)
        chemin.lineTo(rect.left(), cadre.y_horizon + 12 * u)
        chemin.closeSubpath()
        teinte = QLinearGradient(
            0, cadre.y_horizon - (hauteur * 0.62 + relief) * u, 0, cadre.y_horizon
        )
        # Au loin, les collines se fondent dans la couleur de l'horizon
        brume = 0.45 * (1 - palette["jour"])
        for place, couleur in ((0.0, haut), (1.0, bas)):
            teinte.setColorAt(
                place, melanger(lumiere(couleur), palette["ciel_bas"], brume)
            )
        painter.fillPath(chemin, teinte)


def _dessiner_etoiles(painter: QPainter, cadre: Cadre, nuit: float) -> None:
    """Sème les étoiles, visibles la nuit, et à peine le jour au sommet du ciel."""

    hasard, rect = random.Random(31), cadre.rect
    painter.setPen(Qt.PenStyle.NoPen)
    for _ in range(90):
        x = hasard.uniform(rect.left(), rect.right())
        y = hasard.uniform(0, 1) ** 1.5
        rayon, eclat = hasard.uniform(0.45, 1.2) * cadre.u, hasard.uniform(90, 230)
        alpha = eclat * max(nuit * (1 - 0.7 * y), 0.45 * max(0.0, 1 - 6 * y))
        if alpha > 4:
            painter.setBrush(QColor(255, 251, 232, round(alpha)))
            painter.drawEllipse(
                QPointF(x, rect.top() + y * (cadre.y_horizon - rect.top())),
                rayon,
                rayon,
            )


def dessiner_etages(painter: QPainter, cadre: Cadre, nuit: float) -> None:
    """Trace les limites des étages, et la distance qu'elles représentent."""

    # Encre bleue sur le ciel clair, blanche sur le ciel de nuit
    u, clair = cadre.u, nuit < 0.5
    encre = QColor("#1C3A6B") if clair else QColor("#FFFFFF")
    relief = QColor(255, 255, 255, 110) if clair else QColor(8, 14, 40, 130)
    fonte = QFont("Palatino Linotype")
    fonte.setPixelSize(max(9, round(11.5 * u)))
    fonte.setBold(True)
    painter.setFont(fonte)

    altitude = 0.0
    for limite, part in zip(LIMITES_KM, PARTS_ETAGES):
        altitude += part
        y = cadre.y_altitude(altitude)
        ligne = crayon(translucide(encre, 95 if clair else 120), 1.0)
        ligne.setDashPattern([1, 5])
        painter.setPen(ligne)
        painter.drawLine(
            QPointF(cadre.gauche - 2 * u, y), QPointF(cadre.rect.right() - 8 * u, y)
        )

        texte = f"{limite:,} km".replace(",", "\u202f")
        zone = QRectF(cadre.rect.left() + 4 * u, y - 9 * u, 0, 18 * u)
        zone.setRight(cadre.gauche - 7 * u)
        aligne = Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
        painter.setPen(relief)
        painter.drawText(zone.translated(0.4, 0.9), aligne, texte)
        painter.setPen(encre)
        painter.drawText(zone, aligne, texte)


# 2 -- Nuages et oiseaux -------------------------------------------------------


class CielVivant:
    """Nuages qui dérivent, et vols d'oiseaux qui passent de temps en temps."""

    # Attente avant le premier vol, puis entre deux vols, en secondes
    PREMIER_VOL = 6
    ATTENTE = (18, 40)

    # Vitesse d'un vol, en largeurs de scène par seconde
    VITESSE = 0.055

    def __init__(self) -> None:
        self._temps = random.uniform(0, 400)
        self._attente = self.PREMIER_VOL
        self._vol = None

    def avancer(self, delta_s: float, nuit: float) -> None:
        """Fait avancer le ciel."""

        self._temps += delta_s
        if self._vol is not None:
            self._vol["part"] += delta_s * self.VITESSE
            if self._vol["part"] > 1.12:
                self._vol = None
                self._attente = random.uniform(*self.ATTENTE)
            return

        self._attente -= delta_s
        # La nuit, les oiseaux dorment
        if self._attente <= 0 and nuit < 0.5:
            self._vol = {
                "part": -0.12,
                "sens": random.choice((-1, 1)),
                "altitude": random.uniform(0.32, 0.50),
                "nombre": random.randint(4, 7),
            }

    def dessiner_nuages(
        self, painter: QPainter, cadre: Cadre, images: Images, ratio: float
    ) -> None:
        """Dessine les nuages, qui reviennent de l'autre côté une fois sortis."""

        rect, u = cadre.rect, cadre.u
        nuit = images.palette["nuit"]
        painter.save()
        painter.setOpacity(0.88 - 0.55 * nuit)
        for k, (place, altitude, largeur, vitesse) in enumerate(NUAGES):
            largeur *= u
            haut = largeur * 0.50
            image = images.image(
                ("nuage", k),
                QSizeF(largeur * 1.2, haut),
                ratio,
                lambda p, k=k, l=largeur, h=haut: _dessiner_nuage(
                    p, random.Random(70 + k), l * 0.6, h * 0.86, l
                ),
                teinter=True,
            )
            course = rect.width() + 1.2 * largeur
            avance = (place * course + self._temps * vitesse * u) % course
            dessiner_image_mobile(
                painter,
                QPointF(
                    rect.left() - 1.2 * largeur + avance,
                    cadre.y_altitude(altitude) - haut / 2,
                ),
                image,
            )
        painter.restore()

    def dessiner_oiseaux(self, painter: QPainter, cadre: Cadre, images: Images) -> None:
        """Dessine le vol en cours : des oiseaux en V, qui battent des ailes."""

        if self._vol is None:
            return

        vol, u = self._vol, cadre.u
        largeur = cadre.rect.width()
        part = vol["part"] if vol["sens"] == 1 else 1 - vol["part"]
        tete = QPointF(
            cadre.rect.left() + part * largeur,
            cadre.y_altitude(vol["altitude"]) + 9 * u * math.sin(4 * vol["part"]),
        )
        couleur = translucide(images.lumiere("#33466B"), 215)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        for k in range(vol["nombre"]):
            rang = (k + 1) // 2
            cote = 1 if k % 2 else -1
            centre = tete + QPointF(-vol["sens"] * 13 * rang, cote * 6 * rang) * u
            aile = math.sin(self._temps * 6.5 + 0.8 * k)
            e, h = 5.6 * u, (1.6 + 2.6 * aile) * u
            oiseau = QPainterPath(centre + QPointF(-e, -h))
            oiseau.quadTo(centre + QPointF(-e * 0.4, -h * 0.9 - u), centre)
            oiseau.quadTo(
                centre + QPointF(e * 0.4, -h * 0.9 - u), centre + QPointF(e, -h)
            )
            painter.setPen(crayon(couleur, 1.35 * u))
            painter.drawPath(oiseau)
