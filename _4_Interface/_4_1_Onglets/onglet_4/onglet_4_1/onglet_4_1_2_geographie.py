################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_1                                #
# Onglet 4.1.2 – Géographie : terres, pays et frontières projetés              #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math

import numpy as np
from PyQt6.QtCore import QPointF, Qt
from PyQt6.QtGui import QColor, QImage, QPainter, QPainterPath, QPolygonF

from _4_Interface._4_1_Onglets.onglet_4.onglet_4_1.onglet_4_1_1_theme import (
    HAUTS_FONDS,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_7.onglet_4_7_2_mappemonde import (
    projeter_planisphere,
    tracer,
)

# Le planisphère a une largeur de 2, l'équateur est à 0 et l'axe vertical
# descend : ce sont les coordonnées « du monde » utilisées dans tout l'onglet.
PERIODE = 2.0
POLE = float(projeter_planisphere([0.0], [-90.0])[0, 1])

# Ordonnées des parallèles, tous les 30, 15 ou 5 degrés
PARALLELES = {
    pas: projeter_planisphere(np.zeros(180 // pas - 1), np.arange(pas - 90, 90, pas))[
        :, 1
    ]
    for pas in (30, 15, 5)
}

# Cadrage de chaque continent en degrés : ouest, est, sud, nord
CADRAGES = {
    "North America": (-128, -48, 7, 67),
    "South America": (-93, -32, -56, 14),
    "Europe": (-25, 50, 34, 71),
    "Africa": (-26, 60, -36, 38),
    "Asia": (30, 148, -11, 62),
    "Oceania": (112, 232, -47, 20),
    "Antarctica": (-60, 95, -80, -22),
}


# 1 -- Terres ------------------------------------------------------------------


def _tracer_cotes(contour: np.ndarray, points: np.ndarray) -> QPainterPath:
    """Trace un contour sans la coupure artificielle du 180e méridien."""

    chemin = QPainterPath()
    au_bord = np.abs(contour[:, 0]) > 179.9
    coupures = np.flatnonzero(au_bord & np.roll(au_bord, -1))

    if not len(coupures):
        return tracer(points, fermer=True)

    # Le premier point devient celui qui suit une coupure
    points = np.roll(points, -(coupures[0] + 1), axis=0)
    for troncon in np.split(points, coupures[1:] - coupures[0]):
        if len(troncon) > 1:
            chemin.addPath(tracer(troncon))

    return chemin


def tracer_terres(contours: dict) -> dict[str, tuple[QPainterPath, QPainterPath]]:
    """Renvoie, pour chaque continent, le tracé des terres et celui des côtes."""

    resultat = {}

    for continent, liste in contours.items():
        terres, cotes = QPainterPath(), QPainterPath()
        terres.setFillRule(Qt.FillRule.OddEvenFill)

        for contour in liste:
            points = projeter_planisphere(contour[:, 0], contour[:, 1])
            cotes.addPath(_tracer_cotes(contour, points))

            # Les terres débordent un peu du 180e méridien : sans cela, un
            # filet sombre apparaîtrait entre deux copies du monde.
            au_bord = np.abs(contour[:, 0]) > 179.9
            points[au_bord, 0] *= 1.001
            terres.addPath(tracer(points, fermer=True))

        resultat[continent] = (terres, cotes)

    return resultat


def creer_hauts_fonds(terres: dict, largeur: int = 1024) -> QImage:
    """Hauts-fonds qui bordent les côtes, en deux paliers comme les lignes de sonde.

    Leurs bords sont doux : l'image peut être agrandie sans dommage.
    """

    hauteur = round(largeur * POLE)

    masque = QImage(largeur, hauteur, QImage.Format.Format_Grayscale8)
    masque.fill(0)
    painter = QPainter(masque)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.translate(largeur / 2, hauteur / 2)
    painter.scale(largeur / PERIODE, largeur / PERIODE)
    for chemin, _ in terres.values():
        painter.fillPath(chemin, QColor("white"))
    painter.end()

    octets = masque.constBits()
    octets.setsize(masque.sizeInBytes())
    clair = np.frombuffer(octets, np.uint8).reshape(hauteur, -1)[:, :largeur] / 255

    # Flou gaussien, périodique en longitude comme le monde
    frequences = np.hypot(
        np.fft.fftfreq(hauteur)[:, None], np.fft.rfftfreq(largeur)[None, :]
    )
    spectre = np.fft.rfft2(clair)

    def flouter(rayon: float) -> np.ndarray:
        filtre = np.exp(-2 * (np.pi * rayon * frequences) ** 2)
        return np.clip(np.fft.irfft2(spectre * filtre, clair.shape), 0, 1)

    # Le flou diminue en s'éloignant des terres : il donne la distance à la côte
    proche, loin = flouter(largeur / 300), flouter(largeur / 120)
    opacite = 0.3 * np.clip((proche - 0.1) / 0.12, 0, 1)
    opacite += 0.26 * np.clip((loin - 0.07) / 0.06, 0, 1)

    couleur = QColor(HAUTS_FONDS)
    pixels = np.empty((hauteur, largeur, 4), np.uint8)
    for canal, valeur in enumerate((couleur.blue(), couleur.green(), couleur.red())):
        pixels[..., canal] = np.round(valeur * opacite)
    pixels[..., 3] = np.round(255 * opacite)

    # La copie rend l'image indépendante du tableau numpy
    return QImage(
        pixels.tobytes(),
        largeur,
        hauteur,
        4 * largeur,
        QImage.Format.Format_ARGB32_Premultiplied,
    ).copy()


# 2 -- Rose des vents ----------------------------------------------------------


# Placée dans le Pacifique Sud, loin de tout pays : longitude, latitude, rayon
_ROSE = (-111.0, -40.0, 0.066)


def tracer_rose() -> tuple[QPainterPath, QPainterPath]:
    """Rose des vents gravée sur la mer : facettes sombres et traits."""

    longitude, latitude, rayon = _ROSE
    x, y = projeter_planisphere([longitude], [latitude])[0].tolist()
    centre = QPointF(x, y)

    def pointe(degres: float, distance: float) -> QPointF:
        angle = math.radians(degres)
        return centre + QPointF(math.sin(angle), -math.cos(angle)) * rayon * distance

    facettes, traits = QPainterPath(), QPainterPath()
    for distance in (0.6, 0.66):
        traits.addEllipse(centre, rayon * distance, rayon * distance)

    # Graduations entre les deux cercles, puis branches, les principales au-dessus
    for degres in range(0, 360, 15):
        traits.moveTo(pointe(degres, 0.6))
        traits.lineTo(pointe(degres, 0.66))
    for longueur, depart in ((0.56, 45), (1.0, 0)):
        for degres in range(depart, 360, 90):
            for cote, chemin in ((-45, traits), (45, facettes)):
                creux = pointe(degres + cote, 0.17)
                chemin.addPolygon(QPolygonF([centre, creux, pointe(degres, longueur)]))
                chemin.closeSubpath()

    return facettes, traits


# 3 -- Pays et frontières ------------------------------------------------------


class ReseauPays:
    """Pays et frontières terrestres, projetés une fois pour toutes."""

    def __init__(self, graphe_pays: dict, continents: dict[str, str]):
        """``continents`` associe chaque pays à dessiner à son continent."""

        centres = graphe_pays.get("centres", {})

        self.pays = [pays for pays in continents if pays in centres]
        self.continents = [continents[pays] for pays in self.pays]
        self.rang = {pays: i for i, pays in enumerate(self.pays)}

        positions = np.array([centres[pays] for pays in self.pays], dtype=float)
        positions = positions.reshape(-1, 2)
        projection = projeter_planisphere(positions[:, 0], positions[:, 1])
        self.x, self.y = projection[:, 0], projection[:, 1]

        self.aretes = np.array(
            [
                (self.rang[a], self.rang[b])
                for a, b in graphe_pays.get("aretes", [])
                if a in self.rang and b in self.rang
            ],
            dtype=int,
        ).reshape(-1, 2)

        # Une frontière suit toujours le plus court chemin, quitte à franchir
        # le 180e méridien.
        ecart = self.x[self.aretes[:, 1]] - self.x[self.aretes[:, 0]]
        self.ecart_x = (ecart + 1) % PERIODE - 1

        # Les pays aux nombreux voisins sont nommés en premier sur la carte
        self.n_voisins = np.bincount(self.aretes.ravel(), minlength=len(self.pays))
