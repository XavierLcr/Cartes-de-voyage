################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_5_Gares                                       #
# 4.3.5.0 – Ce que toutes les gares ont en commun                              #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

from PyQt6.QtCore import QRectF, Qt
from PyQt6.QtGui import QColor, QFont, QFontMetricsF, QLinearGradient, QPainter

from _0_Utilitaires._0_02_couleurs import (
    assombrir,
    degrade_gauche_droite,
    degrade_haut_bas,
    eclaircir,
)

# La gare est dessinée dans le même repère que le train (environ 31 unités par
# mètre), pour que leurs proportions s'accordent. L'altitude 0 est le dessus du
# rail avant et les hauteurs sont négatives.
#
# À quai, le train couvre les abscisses 147 à 848 et monte jusqu'à -128 : ce qui
# doit rester visible se place à côté de lui ou plus haut.
LARGEUR = 995.0
MILIEU = LARGEUR / 2
Y_NEZ = -30.0  # bord du quai, côté voie
Y_PIED = -50.0  # fond du quai, au pied des bâtiments
Y_AVANT = 58.0  # bord du quai de devant, qui cache le bas du ballast


# 1 -- Surfaces ----------------------------------------------------------------


def pan(y1: float, y2: float, couleur: QColor | str) -> QLinearGradient:
    """Surface verticale, un peu plus claire en haut."""

    return degrade_haut_bas(
        y1, y2, (0.0, eclaircir(couleur, 0.10)), (1.0, assombrir(couleur, 0.12))
    )


def colonne(x1: float, x2: float, couleur: QColor | str) -> QLinearGradient:
    """Poteau rond, éclairé par la gauche."""

    return degrade_gauche_droite(
        x1,
        x2,
        (0.0, assombrir(couleur, 0.15)),
        (0.30, eclaircir(couleur, 0.28)),
        (1.0, assombrir(couleur, 0.35)),
    )


# 2 -- Textes des panneaux -----------------------------------------------------


def ajuster_texte(
    texte: str, famille: str, largeur: float, hauteur: float, taille: float
) -> tuple[list[str], QFont, float]:
    """
    Choisit la plus grande police qui tient dans la place donnée.

    Un nom long est coupé en deux lignes si cela permet de l'écrire plus gros.
    Renvoie les lignes, la police et la largeur occupée.
    """

    police = QFont(famille)
    police.setBold(True)
    police.setPixelSize(100)
    mesure = QFontMetricsF(police).horizontalAdvance

    mots = texte.split()
    candidats = [[texte]] + [
        [" ".join(mots[:k]), " ".join(mots[k:])] for k in range(1, len(mots))
    ]

    def corps(lignes: list[str]) -> float:
        plus_longue = max(1.0, max(mesure(ligne) for ligne in lignes))
        return min(taille, 100 * largeur / plus_longue, hauteur / (1.2 * len(lignes)))

    lignes = max(candidats, key=corps)
    pixels = max(1, int(corps(lignes)))
    police.setPixelSize(pixels)

    return lignes, police, max(mesure(ligne) for ligne in lignes) * pixels / 100


def ecrire(
    painter: QPainter,
    rect: QRectF,
    lignes: list[str],
    police: QFont,
    couleur: QColor | str,
) -> None:
    """Écrit une ou deux lignes centrées dans `rect`."""

    interligne = police.pixelSize() * 1.2
    y = rect.center().y() - interligne * len(lignes) / 2

    painter.setFont(police)
    painter.setPen(QColor(couleur))
    for i, ligne in enumerate(lignes):
        painter.drawText(
            QRectF(rect.left(), y + i * interligne, rect.width(), interligne),
            Qt.AlignmentFlag.AlignCenter | Qt.TextFlag.TextDontClip,
            ligne,
        )


# 3 -- Gare --------------------------------------------------------------------


class Gare:
    """
    Gare d'une étape du voyage.

    Le train se glisse entre `peindre_arriere` et `peindre_avant`. Chaque gare
    définit `peindre_decor` et `peindre_signaletique`, et `peindre_avant` si elle
    a quelque chose devant le train.
    """

    HAUTEUR = 300.0  # hauteur minimale au-dessus du rail
    REMPLIT_LA_SCENE = True  # la gare occupe tout le cadre et y est découpée

    largeur = LARGEUR  # étendue de la gare à faire tenir dans la scène

    def largeur_recommandee(self, hauteur_scene: float) -> float:
        """Largeur conseillée pour une scène de cette hauteur."""

        return hauteur_scene * 3.4

    def _ouvrir(
        self, painter: QPainter, rect: QRectF, y_rail: float | None
    ) -> tuple[float, float, float, float]:
        """
        Place le painter dans le repère de la gare.

        Renvoie les bords gauche, droit, haut et bas de `rect` dans ce repère.
        Il faut ensuite appeler `painter.restore()`.
        """

        if y_rail is None:
            y_rail = rect.top() + rect.height() * 0.70

        place = max(1.0, y_rail - rect.top())
        echelle = min(rect.width() / self.largeur, place / self.HAUTEUR)
        demi = rect.width() / 2 / echelle

        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        if self.REMPLIT_LA_SCENE:
            painter.setClipRect(rect, Qt.ClipOperation.IntersectClip)
        painter.translate(rect.center().x(), y_rail)
        painter.scale(echelle, echelle)
        painter.translate(-MILIEU, 0.0)

        return (
            MILIEU - demi,
            MILIEU + demi,
            (rect.top() - y_rail) / echelle,
            (rect.bottom() - y_rail) / echelle,
        )

    def peindre_decor(
        self, painter: QPainter, rect: QRectF, y_rail: float | None = None
    ) -> None:
        """
        Dessine tout ce qui ne dépend ni du nom de la gare, ni du feu.

        C'est la partie la plus longue à peindre : l'animation la prépare avant
        que la gare ne soit visible.
        """

        raise NotImplementedError

    def peindre_signaletique(
        self,
        painter: QPainter,
        rect: QRectF,
        nom_pays: str | None = None,
        i: int | None = None,
        n: int | None = None,
        y_rail: float | None = None,
    ) -> None:
        """Dessine le nom de la gare, la progression et le feu."""

        raise NotImplementedError

    def peindre_avant(
        self, painter: QPainter, rect: QRectF, y_rail: float | None = None, **kwargs
    ) -> None:
        """Dessine ce qui passe devant le train. Par défaut, rien ne le masque."""

    def peindre_arriere(
        self,
        painter: QPainter,
        rect: QRectF,
        nom_pays: str | None = None,
        i: int | None = None,
        n: int | None = None,
        y_rail: float | None = None,
        **kwargs,
    ) -> None:
        """Dessine toute la partie de la gare située derrière le train."""

        self.peindre_decor(painter, rect, y_rail)
        self.peindre_signaletique(painter, rect, nom_pays, i, n, y_rail)

    def peindre(
        self,
        painter: QPainter,
        rect: QRectF,
        nom_pays: str | None = None,
        i: int | None = None,
        n: int | None = None,
        y_rail: float | None = None,
        **kwargs,
    ) -> None:
        """Dessine la gare entièrement, sans train."""

        self.peindre_arriere(painter, rect, nom_pays, i, n, y_rail)
        self.peindre_avant(painter, rect, y_rail=y_rail, **kwargs)
