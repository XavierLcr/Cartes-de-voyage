################################################################################
# Projet de cartes de voyage                                                   #
# _0_Utilitaires                                                               #
# 0.24 – Drapeaux et images                                                    #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import os
from collections.abc import Mapping

from PIL import Image
from PyQt6.QtCore import QPointF, Qt
from PyQt6.QtGui import QIcon, QImage, QPainter, QPixmap


# 1 -- Drapeaux ----------------------------------------------------------------


## 1.1 -- Drapeau brut ---------------------------------------------------------


def recuperer_drapeau(chemin: str, pays: str):
    """Charge le drapeau PNG d'un pays et le convertit en RGB.

    Retourne None si le fichier est absent du dossier `chemin`.
    """

    # Construction du nom du fichier
    pays = f"{pays}.png"

    # Chargement (si le fichier existe)
    if pays in os.listdir(chemin):
        return Image.open(os.path.join(chemin, pays)).convert("RGB")
    else:
        return None


## 1.2 -- Drapeau affiché dans l'interface -------------------------------------


def recuperer_drapeau_icon(
    chemin: str,
    pays: str,
    taille: int | None = 16,
    fallback_onu: bool = False,
    icone: bool = True,
):
    """Charge un drapeau en QPixmap ou QIcon, avec redimensionnement.

    Si le fichier est absent et `fallback_onu` est vrai, utilise le drapeau
    des Nations unies comme solution de repli.
    """
    fichier = f"{pays}.png"
    chemin_complet = os.path.join(chemin, fichier)

    if os.path.isfile(chemin_complet):
        pixmap = QPixmap(chemin_complet)

        # Redimensionner en gardant un rendu net
        if taille is not None:
            pixmap = pixmap.scaled(
                taille,
                taille,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
        return QIcon(pixmap) if icone else pixmap

    # Repli sur le drapeau de l'ONU lorsque le pays est absent.
    if fallback_onu:

        return recuperer_drapeau_icon(
            chemin=chemin,
            pays="United Nations",
            taille=taille,
            fallback_onu=False,
            icone=icone,
        )

    return None


## 1.3 -- Dictionnaire des drapeaux --------------------------------------------


class Drapeaux(Mapping):
    """Dictionnaire des drapeaux, chacun étant chargé à sa première lecture.

    Les charger tous d'avance prendrait plusieurs secondes. Parcourir les valeurs
    du dictionnaire les charge toutes : mieux vaut lire les seuls pays utiles.
    """

    def __init__(self, chemin: str, liste_pays: list):
        self._chemin = chemin
        self._pays = dict.fromkeys(liste_pays)
        self._images = {}

    def __getitem__(self, pays: str) -> QPixmap | None:
        if pays not in self._pays:
            raise KeyError(pays)

        if pays not in self._images:
            self._images[pays] = recuperer_drapeau_icon(
                chemin=self._chemin,
                pays=pays,
                taille=None,
                fallback_onu=True,
                icone=False,
            )
        return self._images[pays]

    def __contains__(self, pays) -> bool:
        return pays in self._pays

    def __iter__(self):
        return iter(self._pays)

    def __len__(self) -> int:
        return len(self._pays)


# 2 -- Image qui se déplace lentement ------------------------------------------


def dessiner_image_mobile(
    painter: QPainter, position: QPointF, image: QPixmap | QImage
) -> None:
    """
    Dessine une image à une position qui peut tomber entre deux pixels.

    Sans agrandissement, Qt pose toujours une image sur un pixel entier, même
    avec ``SmoothPixmapTransform`` : une image lente avance alors par à-coups.
    Une échelle à peine différente de 1 l'oblige à calculer les positions
    intermédiaires. Le bord de l'image doit être transparent.
    """

    painter.save()
    painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
    painter.translate(position)
    painter.scale(1.0005, 1.0005)
    origine = QPointF(0.0, 0.0)
    if isinstance(image, QImage):
        painter.drawImage(origine, image)
    else:
        painter.drawPixmap(origine, image)
    painter.restore()
