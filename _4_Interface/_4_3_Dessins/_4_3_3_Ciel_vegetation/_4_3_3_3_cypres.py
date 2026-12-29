################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_3_Ciel_vegetation                             #
# 4.3.3.3 – Classe de création des cyprès                                      #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math
import random

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QColor,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QRadialGradient,
)


# 1 -- Fonctions de dessin d'un cyprès -----------------------------------------


## 1.1 -- Couleurs et silhouette -----------------------------------------------


def _melanger(
    couleur_1: QColor,
    couleur_2: QColor,
    poids: float,
) -> QColor:
    """Mélange deux couleurs : 0 renvoie la première, 1 la seconde."""

    poids = max(0.0, min(1.0, poids))

    return QColor(
        round(couleur_1.red() * (1 - poids) + couleur_2.red() * poids),
        round(couleur_1.green() * (1 - poids) + couleur_2.green() * poids),
        round(couleur_1.blue() * (1 - poids) + couleur_2.blue() * poids),
    )


def _profil(t: float) -> float:
    """
    Demi-largeur du feuillage, entre 0 et 1, à la hauteur t.

    t = 0 au sommet et 1 à la base : pointe fine, ventre aux deux tiers, puis
    resserrement au-dessus du tronc.
    """

    return math.sin(math.pi * (0.004 + 0.80 * t**0.88)) ** 0.95


## 1.2 -- Tronc et ombre -------------------------------------------------------


def _dessiner_pied(painter: QPainter, rect: QRectF, couleur_tronc: QColor) -> None:
    """Dessine l'ombre au sol, puis le tronc légèrement évasé."""

    cx, y_bas = rect.center().x(), rect.bottom()
    l, h = rect.width(), rect.height()

    # Ombre étirée à l'opposé du soleil
    painter.save()
    painter.translate(cx + l * 0.28, y_bas)
    painter.scale(1.0, 0.16)
    ombre = QRadialGradient(QPointF(0, 0), l * 0.95)
    ombre.setColorAt(0.0, QColor(24, 28, 22, 135))
    ombre.setColorAt(0.5, QColor(24, 28, 22, 70))
    ombre.setColorAt(1.0, QColor(24, 28, 22, 0))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(ombre)
    painter.drawEllipse(QPointF(0, 0), l * 0.95, l * 0.95)
    painter.restore()

    painter.setPen(Qt.PenStyle.NoPen)
    tronc = QPainterPath(QPointF(cx - l * 0.115, y_bas))
    tronc.quadTo(cx - l * 0.055, y_bas - h * 0.03, cx - l * 0.050, y_bas - h * 0.13)
    tronc.lineTo(cx + l * 0.050, y_bas - h * 0.13)
    tronc.quadTo(cx + l * 0.055, y_bas - h * 0.03, cx + l * 0.115, y_bas)
    tronc.closeSubpath()

    bois = QLinearGradient(cx - l * 0.10, 0, cx + l * 0.10, 0)
    bois.setColorAt(0.0, _melanger(couleur_tronc, QColor("#D1A875"), 0.30))
    bois.setColorAt(0.45, couleur_tronc)
    bois.setColorAt(1.0, _melanger(couleur_tronc, QColor("#2C211A"), 0.55))
    painter.setBrush(bois)
    painter.drawPath(tronc)


## 1.3 -- Feuillage ------------------------------------------------------------


def _dessiner_feuillage(
    painter: QPainter,
    rect: QRectF,
    couleur_feuillage: QColor,
    graine: int,
) -> None:
    """
    Dessine le feuillage : une masse sombre, puis des touffes dressées.

    Les touffes sont peintes du bas vers le haut et de l'ombre à la lumière,
    qui vient du haut à gauche.
    """

    rng = random.Random(graine)
    cx, l, h = rect.center().x(), rect.width(), rect.height()
    y_haut, y_bas = rect.top(), rect.bottom() - h * 0.055
    demi = l * 0.46

    sombre = _melanger(couleur_feuillage, QColor("#07170D"), 0.58)
    clair = _melanger(couleur_feuillage, QColor("#C9D68A"), 0.42)

    # -- Masse du feuillage ------------------------------------------------------

    n = 26
    points = [
        QPointF(
            cx + cote * demi * _profil(i / n) * rng.uniform(0.86, 0.97),
            y_haut + (y_bas - y_haut) * i / n,
        )
        for cote, indices in ((1, range(n + 1)), (-1, range(n, -1, -1)))
        for i in indices
    ]
    masse = QPainterPath((points[-1] + points[0]) / 2)
    for point, suivant in zip(points, points[1:] + points[:1]):
        masse.quadTo(point, (point + suivant) / 2)

    volume = QLinearGradient(cx - demi, 0, cx + demi, 0)
    volume.setColorAt(0.0, couleur_feuillage)
    volume.setColorAt(0.35, _melanger(couleur_feuillage, sombre, 0.35))
    volume.setColorAt(1.0, sombre)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(volume)
    painter.drawPath(masse)

    # -- Touffes -----------------------------------------------------------------

    touffes = []
    for _ in range(330):
        t = 0.03 + 0.97 * rng.random() ** 0.75
        u = rng.uniform(-1.0, 1.0)
        # Lumière : bord gauche clair, droit sombre, avec un peu de hasard
        lumiere = 0.50 - 0.52 * u - 0.12 * t + rng.gauss(0, 0.17)
        touffes.append((lumiere, t, u))

    for lumiere, t, u in sorted(touffes):
        largeur = demi * _profil(t)
        x = cx + u * largeur * 0.93
        y = y_haut + (y_bas - y_haut) * t
        longueur = h * rng.uniform(0.045, 0.080) * (0.55 + 0.45 * _profil(t))
        epaisseur = l * rng.uniform(0.040, 0.075) * (0.45 + 0.55 * _profil(t))

        # Rameaux dressés, à peine écartés de l'axe
        penche = longueur * (0.20 * u + rng.uniform(-0.05, 0.05))
        pointe = QPointF(x + penche, max(y_haut - h * 0.004, y - longueur))
        touffe = QPainterPath(QPointF(x, y + longueur * 0.25))
        touffe.quadTo(QPointF(x - epaisseur, y - longueur * 0.15), pointe)
        touffe.quadTo(
            QPointF(x + epaisseur, y - longueur * 0.15), QPointF(x, y + longueur * 0.25)
        )

        lumiere = max(0.0, min(1.0, lumiere))
        teinte = (
            _melanger(sombre, couleur_feuillage, lumiere * 2)
            if lumiere < 0.5
            else _melanger(couleur_feuillage, clair, lumiere * 2 - 1)
        )
        teinte.setAlpha(215)
        painter.setBrush(teinte)
        painter.drawPath(touffe)

    # -- Flèche du sommet ----------------------------------------------------------

    stylo = QPen(_melanger(couleur_feuillage, sombre, 0.3), max(0.8, l * 0.035))
    stylo.setCapStyle(Qt.PenCapStyle.RoundCap)
    painter.setPen(stylo)
    painter.drawLine(QPointF(cx, y_haut + h * 0.05), QPointF(cx + l * 0.01, y_haut))


## 1.4 -- Cyprès complet -------------------------------------------------------


def _dessiner_un_cypres(
    painter: QPainter,
    rect: QRectF,
    couleur_feuillage: QColor | str = "#315A3A",
    couleur_tronc: QColor | str = "#6B5140",
    graine: int = 0,
) -> None:
    """Dessine un cyprès complet, dont le pied touche le bas du rectangle."""

    if rect.width() <= 0 or rect.height() <= 0:
        return

    painter.save()
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)

    _dessiner_pied(painter, rect, QColor(couleur_tronc))
    _dessiner_feuillage(painter, rect, QColor(couleur_feuillage), graine)

    painter.restore()


# 2 -- Classe de gestion des cyprès --------------------------------------------


class Cypres:
    """
    Gère une allée de cyprès, symétrique par rapport au centre de la scène.

    Les positions et dimensions sont exprimées relativement à la scène
    afin de conserver le même décor lors d'un redimensionnement.
    """

    # Largeur d'un cyprès, en part de sa hauteur
    PROPORTION = 0.21

    def __init__(
        self,
        n_par_cote: int = 3,
        x_debut: float = 0.02,
        x_fin: float = 0.14,
        proportion_sol: float = 0.40,
        hauteur_min: float = 0.30,
        hauteur_max: float = 0.42,
        couleurs_feuillage: list[str] | None = None,
        couleur_tronc: str = "#6B5140",
        graine: int | None = None,
    ) -> None:
        """
        x_debut, x_fin : axes du premier et du dernier cyprès de gauche, en
        part de la largeur de la scène. Ceux de droite leur font pendant.
        """

        self.n_par_cote = max(1, n_par_cote)
        self.x_debut = x_debut
        self.x_fin = x_fin
        self.proportion_sol = proportion_sol
        self.hauteur_min = hauteur_min
        self.hauteur_max = hauteur_max

        self.couleurs_feuillage = couleurs_feuillage or [
            "#3B6543",
            "#42704A",
            "#3F6148",
        ]
        self.couleur_tronc = QColor(couleur_tronc)
        self.graine = graine

        self.arbres = []
        self.generer()

    # 2.1 -- Génération --------------------------------------------------------

    def generer(self) -> None:
        """Génère les cyprès, à intervalles réguliers de chaque côté."""

        rng = random.Random(self.graine)
        self.arbres = []

        for i in range(self.n_par_cote):
            part = i / max(1, self.n_par_cote - 1)
            x = self.x_debut + (self.x_fin - self.x_debut) * part

            # Grands et petits alternent : même taille des deux côtés, à peu près
            taille = self.hauteur_max if i % 2 else self.hauteur_min

            for position in (x, 1.0 - x):
                self.arbres.append(
                    {
                        "x": position,
                        "hauteur": taille * rng.uniform(0.96, 1.04),
                        # Les plus petits sont un peu en avant des grands
                        "decalage_sol": 0.0 if i % 2 else 0.010,
                        "couleur_feuillage": rng.choice(self.couleurs_feuillage),
                        "graine": rng.randint(0, 1_000_000),
                    }
                )

        self.arbres.sort(key=lambda arbre: arbre["decalage_sol"])

    # 2.2 -- Dessin ------------------------------------------------------------

    def dessiner(self, painter: QPainter, rect_scene: QRectF) -> None:
        """Dessine l'ensemble des cyprès dans la scène."""

        y_sol = rect_scene.bottom() - rect_scene.height() * self.proportion_sol

        for arbre in self.arbres:
            hauteur = rect_scene.height() * arbre["hauteur"]
            largeur = hauteur * self.PROPORTION
            y_pied = y_sol + rect_scene.height() * arbre["decalage_sol"]

            _dessiner_un_cypres(
                painter=painter,
                rect=QRectF(
                    rect_scene.left() + rect_scene.width() * arbre["x"] - largeur / 2,
                    y_pied - hauteur,
                    largeur,
                    hauteur,
                ),
                couleur_feuillage=arbre["couleur_feuillage"],
                couleur_tronc=self.couleur_tronc,
                graine=arbre["graine"],
            )
