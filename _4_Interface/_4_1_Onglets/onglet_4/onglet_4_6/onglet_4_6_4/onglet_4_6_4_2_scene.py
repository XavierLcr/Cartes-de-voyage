################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_6/onglet_4_6_4                   #
# Onglet 4.6.4.2 – Places et lumière de la scène                               #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

from functools import lru_cache

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QImage, QPainter, QRadialGradient

from _0_Utilitaires._0_2_fonctions_graphiques import interpoler_couleurs
from _4_Interface._4_3_Dessins._4_3_2_Mer._4_3_2_00_outils import (
    melanger,
    translucide,
)


# 1 -- Places ------------------------------------------------------------------


class Places:
    """
    Emplacement de chaque objet sur le rebord de la fenêtre.

    Les objets gardent leurs proportions : toutes les mesures sont des multiples de
    ``unite``, qui vaut 1 sur une carte de 484 x 284.

    ratio : pixels de l'écran par pixel de Qt. La boule est calée sur les pixels de
    l'écran, pour que sa scène reste nette.
    """

    def __init__(self, rect: QRectF, ratio: float = 1.0) -> None:
        self.rect = rect
        self.unite = u = min(rect.width() / 484, rect.height() / 284)

        # Haut du rebord de bois, bas de la fenêtre
        self.rebord = rect.top() + rect.height() * 0.755

        # Boule : rayon, hauteur du socle, puis centre
        self.rayon = round(180 * u * ratio) / ratio / 2
        self.socle = 50.5 * u
        x = rect.left() + rect.width() * 0.305 - self.rayon
        y = self.rebord + 20.5 * u - self.socle - 1.8 * self.rayon
        self.boule = QPointF(
            round(x * ratio) / ratio + self.rayon, round(y * ratio) / ratio + self.rayon
        )

        # Ardoise, au-dessus de son chevalet
        self.ardoise = QRectF(0, 0, 177 * u, 135 * u)
        self.ardoise.moveCenter(
            QPointF(rect.left() + rect.width() * 0.7175, self.rebord - 100 * u)
        )

        # Pieds de la lavande, de l'appareil photo et de la tasse de thé
        self.lavande = QPointF(self.boule.x() - 111 * u, self.rebord + 27 * u)
        self.appareil = QPointF(
            self.ardoise.center().x() + 67 * u, self.rebord + 32 * u
        )
        self.tasse = QPointF(self.ardoise.center().x() - 12 * u, self.rebord + 41 * u)

        # Montant de la fenêtre, entre la boule et l'ardoise
        self.montant = QRectF(rect.left() + rect.width() * 0.515, rect.top(), 10 * u, 0)
        self.montant.setBottom(self.rebord)

    def zone_boule(self) -> QRectF:
        """Carré qui contient le verre de la boule."""

        r = self.rayon
        return QRectF(self.boule.x() - r, self.boule.y() - r, 2 * r, 2 * r)

    def plaque(self) -> QRectF:
        """Plaque de laiton du socle, où est gravé le nom du pays."""

        r, haut = self.rayon, self.boule.y() + 0.8 * self.rayon
        return QRectF(
            self.boule.x() - 0.64 * r,
            haut + 0.25 * self.socle,
            1.28 * r,
            0.46 * self.socle,
        )


# 2 -- Lumière -----------------------------------------------------------------


class LumiereDuSalon:
    """
    Couleurs de la scène selon l'heure qu'il est.

    palette : part de chaque moment de la journée ('nuit', 'aube', 'jour' et
    'crepuscule', somme = 1).
    """

    MOMENTS = ("nuit", "aube", "jour", "crepuscule")

    # Ciel, du haut vers l'horizon
    CIEL = {
        "nuit": ("#141B45", "#36407F", "#8C6AA0"),
        "aube": ("#93B7E2", "#E3D3E4", "#FFD9BC"),
        "jour": ("#7DB2EA", "#B9D8F6", "#F2F1F7"),
        "crepuscule": ("#6D78BE", "#D59BB4", "#FFC09A"),
    }

    # Mobilier : en plein jour, puis la nuit
    MOBILIER = {
        "cadre": ("#F4F6FD", "#7480B4"),
        "cadre_ombre": ("#B9C4E2", "#3D4880"),
        "rideau": ("#C7C3EC", "#5B5897"),
        "rideau_ombre": ("#928DC9", "#35346A"),
        "bois_clair": ("#CDA581", "#9A705C"),
        "bois": ("#A87D5D", "#734F44"),
        "bois_ombre": ("#74503C", "#432C2F"),
        "poutre_clair": ("#7C5A48", "#4A3436"),
        "poutre": ("#5F4236", "#38272D"),
        "poutre_ombre": ("#3A2623", "#21171F"),
        "socle_clair": ("#9A5F3C", "#8A5442"),
        "socle": ("#6D3E28", "#58332E"),
        "socle_ombre": ("#3E2119", "#2B1820"),
        "chevalet": ("#C79468", "#94674F"),
        "chevalet_ombre": ("#8D5F3C", "#573931"),
    }

    def __init__(self, palette: dict) -> None:
        self.poids = {moment: palette[moment] for moment in self.MOMENTS}
        self.nuit = palette["nuit"]
        self.rasante = palette["aube"] + palette["crepuscule"]

    def __getitem__(self, nom: str) -> QColor:
        """Couleur d'un élément du mobilier."""

        return self._dorer(melanger(*self.MOBILIER[nom], self.nuit))

    def __call__(self, couleur: QColor | str, profondeur: float = 0.30) -> QColor:
        """
        Couleur d'un objet du salon, donnée en plein jour.

        profondeur : ce que la nuit lui enlève. La boule éclaire ce qui l'entoure.
        """

        return self._dorer(melanger(couleur, "#1C2148", profondeur * self.nuit))

    def dehors(self, couleur: QColor | str, profondeur: float = 0.60) -> QColor:
        """Couleur d'un élément du paysage, plus sombre que le salon la nuit."""

        return self._dorer(melanger(couleur, "#262F7C", profondeur * self.nuit))

    def ciel(self) -> list[QColor]:
        """Trois couleurs du ciel, du haut vers l'horizon."""

        return [
            interpoler_couleurs(
                {moment: self.CIEL[moment][i] for moment in self.MOMENTS},
                poids=self.poids,
                retour="qcolor",
                espace="rvb",
            )
            for i in range(3)
        ]

    def _dorer(self, couleur: QColor) -> QColor:
        """Ajoute la lumière chaude du matin et du soir."""

        return melanger(couleur, "#E88A5E", 0.13 * self.rasante)


# 3 -- Taches floues -----------------------------------------------------------


@lru_cache(maxsize=32)
def tache_floue(rgb: int, milieu: float) -> QImage:
    """
    Tache ronde aux bords fondus, à étirer sur la place voulue.

    milieu : opacité à mi-chemin du bord. L'image est gardée : la poser coûte bien
    moins cher que de remplir un dégradé à chaque fois.
    """

    cote = 32
    image = QImage(cote, cote, QImage.Format.Format_ARGB32_Premultiplied)
    image.fill(Qt.GlobalColor.transparent)
    degrade = QRadialGradient(cote / 2, cote / 2, cote / 2)
    for part, reste in ((0, 1), (0.5, milieu), (0.75, 0.38 * milieu), (1, 0)):
        degrade.setColorAt(part, translucide(QColor(rgb), round(255 * reste)))
    painter = QPainter(image)
    painter.fillRect(image.rect(), degrade)
    painter.end()
    return image


def poser_tache(
    painter: QPainter, image: QImage, centre: QPointF, rx: float, ry: float
) -> None:
    """Étire une tache floue autour de ce point."""

    painter.drawImage(
        QRectF(centre.x() - rx, centre.y() - ry, 2 * rx, 2 * ry),
        image,
        QRectF(image.rect()),
    )
