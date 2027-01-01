################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_1                                           #
# Onglet 1 – Nuancier : exemples des couleurs que prendront les cartes         #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import random

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QImage, QPainter, QPainterPath, QPen, QPixmap
from PyQt6.QtWidgets import QSizePolicy, QWidget

from _0_Utilitaires._0_2_fonctions_graphiques import generer_couleur_aleatoire_hex
from _3_Calculs._3_6_coloriage import (
    NUANCES_CONTINENTS,
    couleurs_drapeau,
    image_du_pays,
)

# Pays donnés en exemple lorsque le profil n'a encore aucun voyage
PAYS_EXEMPLE = ["France", "Brazil", "Japan", "Senegal", "Canada", "Australia"]

# Drapeaux utilisés au plus : chacun prend un peu de temps à charger
DRAPEAUX_MAX = 5


# 1 -- Choix des couleurs ------------------------------------------------------


def couleurs_des_teintes(teintes: list, nuances: dict, nombre: int) -> list:
    """Tire des couleurs réparties sur toutes les teintes, de la première à la dernière."""

    teintes = sorted(teintes)
    return [
        QColor(
            generer_couleur_aleatoire_hex(
                preset=nuances,
                teintes_autorisees=[teintes[int((i + 0.5) * len(teintes) / nombre)]],
            )
        )
        for i in range(nombre)
    ]


def couleurs_des_drapeaux(
    chemin: str, pays: list, nuances: dict | None, nombre: int
) -> list:
    """
    Tire des couleurs dans des drapeaux, comme le font les cartes.

    chemin : dossier des drapeaux.
    nuances : si elles sont données, seule la teinte du drapeau est gardée.
    """

    listes = []
    for nom in pays:
        couleurs, vives = couleurs_drapeau(chemin, nom)
        choix = (vives or couleurs) if nuances is not None else couleurs
        if choix:
            listes.append(choix)
    if not listes:
        return []

    couleurs = []
    for i in range(nombre):
        couleur = QColor(*random.choice(listes[i % len(listes)]))
        if nuances is not None:
            couleur = QColor(
                generer_couleur_aleatoire_hex(
                    preset=nuances, teintes_autorisees=[max(0, couleur.hueF())]
                )
            )
        couleurs.append(couleur)

    return couleurs


def couleurs_des_visites(continents: list, nombre: int) -> list:
    """Donne quelques nuances de chaque continent, de la plus claire à la plus foncée.

    Plus il y a de continents, moins chacun en montre.
    """

    choisis = [nom for nom in NUANCES_CONTINENTS if nom in continents]
    par_continent = min(5, max(1, nombre // len(choisis)))
    return [
        QColor(NUANCES_CONTINENTS[nom][round((i + 0.5) * 5 / par_continent - 0.5)])
        for nom in choisis
        for i in range(par_continent)
    ]


def images_des_pays(coloriage: str, chemin: str, pays: list) -> list[QPixmap]:
    """Donne les drapeaux ou les dessins de quelques pays, en petit."""

    images = []
    for nom in pays:
        image = image_du_pays(coloriage, nom, chemin_drapeaux=chemin, cote=256)
        if image is not None:
            image = image.resize((image.width * 128 // image.height, 128))
            octets = image.convert("RGBA").tobytes()
            images.append(
                QPixmap.fromImage(
                    QImage(
                        octets,
                        image.width,
                        image.height,
                        QImage.Format.Format_RGBA8888,
                    )
                )
            )
    return images


# 2 -- Nuancier ----------------------------------------------------------------


class Nuancier(QWidget):
    """Rangée de petits timbres, chacun rempli d'une couleur possible des cartes."""

    NOMBRE = 9
    LARGEUR_TIMBRE = 23
    HAUTEUR_TIMBRE = 16

    # Inclinaisons des timbres, comme s'ils étaient posés à la main
    ANGLES = (-4, 3, -2, 5, -3, 2, -5, 3, -2)

    def __init__(self, parent=None):
        super().__init__(parent)

        self.couleurs = []
        self.images = []
        self.setFixedHeight(19)
        self.setMinimumWidth(self.NOMBRE * 20)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

    def afficher(self, couleurs: list, images: list | None = None):
        """
        Remplace les couleurs montrées.

        images : drapeaux ou dessins à imprimer sur les timbres, à la place.
        """

        self.couleurs = couleurs
        self.images = images or []
        self.update()

    def _contour_timbre(self) -> QPainterPath:
        """Donne le contour dentelé d'un timbre, centré sur l'origine."""

        l, h = self.LARGEUR_TIMBRE, self.HAUTEUR_TIMBRE
        timbre = QPainterPath()
        timbre.addRect(QRectF(-l / 2, -h / 2, l, h))

        dents = QPainterPath()
        for cote, autre, vertical in ((l, h, False), (h, l, True)):
            n = round(cote / 3.6)
            for i in range(n):
                x = -cote / 2 + (i + 0.5) * cote / n
                for y in (-autre / 2, autre / 2):
                    dents.addEllipse(
                        QPointF(y, x) if vertical else QPointF(x, y), 0.95, 0.95
                    )

        return timbre.subtracted(dents)

    @staticmethod
    def _imprimer(painter: QPainter, zone: QRectF, image: QPixmap):
        """Remplit une zone avec le milieu d'une image, sans la déformer."""

        largeur = min(image.width(), image.height() * zone.width() / zone.height())
        source = QRectF(0, 0, largeur, largeur * zone.height() / zone.width())
        source.moveCenter(QPointF(image.width() / 2, image.height() / 2))
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        painter.drawPixmap(zone, image, source)

    def paintEvent(self, event):
        """Dessine les timbres, répartis sur toute la largeur."""

        if not self.couleurs:
            return

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        contour = self._contour_timbre()
        interieur = QRectF(
            0, 0, self.LARGEUR_TIMBRE - 5.6, self.HAUTEUR_TIMBRE - 5.6
        ).translated(-self.LARGEUR_TIMBRE / 2 + 2.8, -self.HAUTEUR_TIMBRE / 2 + 2.8)
        pas = min(self.width() / len(self.couleurs), self.LARGEUR_TIMBRE * 1.6)

        for i, couleur in enumerate(self.couleurs):
            painter.save()
            painter.translate(pas * (i + 0.5), self.height() / 2)
            painter.rotate(self.ANGLES[i % len(self.ANGLES)])
            painter.fillPath(contour.translated(0.4, 1.0), QColor(30, 35, 70, 60))

            # Les fins traits détachent les timbres et les couleurs claires.
            painter.setPen(QPen(QColor(60, 70, 110, 110), 0.6))
            painter.setBrush(QColor("#FBFCFF"))
            painter.drawPath(contour)
            painter.setPen(QPen(QColor(60, 70, 110, 70), 0.5))
            if self.images:
                self._imprimer(painter, interieur, self.images[i % len(self.images)])
                painter.setBrush(Qt.BrushStyle.NoBrush)
            else:
                painter.setBrush(couleur)
            painter.drawRect(interieur)
            painter.restore()

        painter.end()
