################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_9_Traits                                      #
# 4.3.9 – Icônes des traits d'une région                                       #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math
from functools import lru_cache

from PyQt6.QtCore import QRectF, Qt
from PyQt6.QtGui import QColor, QImage, QPainter

from _4_Interface._4_3_Dessins._4_3_9_Traits._4_3_9_1_climats import CLIMATS
from _4_Interface._4_3_Dessins._4_3_9_Traits._4_3_9_2_cuisines import CUISINES
from _4_Interface._4_3_Dessins._4_3_9_Traits._4_3_9_3_milieux import (
    dessiner_mer,
    dessiner_montagne,
)
from _4_Interface._4_3_Dessins._4_3_9_Traits._4_3_9_4_langue_et_richesse import (
    dessiner_langue,
    dessiner_pieces,
)
from _4_Interface._4_3_Dessins._4_3_9_Traits._4_3_9_5_saisons import dessiner_saison

# Côté du carré dans lequel les icônes sont dessinées
COTE = 24

# Dessin de chaque thème, à partir de sa valeur pour la région
DESSINS = {
    "climat": lambda painter, climat: CLIMATS[climat](painter),
    "cuisines": lambda painter, cuisine: CUISINES[cuisine](painter),
    "langues": dessiner_langue,
    "mer": lambda painter, _: dessiner_mer(painter),
    "montagne": lambda painter, _: dessiner_montagne(painter),
    "richesse": dessiner_pieces,
    "saison": dessiner_saison,
}


# 1 -- Dessins -----------------------------------------------------------------


@lru_cache(maxsize=512)
def image_trait(theme: str, valeur, cote: int, eteinte: str | None = None) -> QImage:
    """
    Icône d'un trait, sur un carré de ce nombre de pixels.

    eteinte : couleur unie de l'icône éteinte, ou None pour garder ses couleurs.
    """

    image = QImage(cote, cote, QImage.Format.Format_ARGB32_Premultiplied)
    image.fill(Qt.GlobalColor.transparent)

    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.scale(cote / COTE, cote / COTE)
    DESSINS[theme](painter, valeur)

    if eteinte is not None:
        painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceIn)
        painter.fillRect(QRectF(0, 0, COTE, COTE), QColor(eteinte))
    painter.end()
    return image


def dessiner_traits(
    painter: QPainter, zone: QRectF, traits: list, cote: float, eteinte: str
) -> None:
    """
    Aligne les icônes des traits dans une zone, chacune à sa place.

    Un trait en commun avec les voyages est en couleurs, les autres sont éteints. La
    meilleure saison, qui est un conseil, est toujours en couleurs.
    Une région sans ce trait laisse la place vide.
    """

    if not traits:
        return

    pas = zone.width() / len(traits)
    pixels = math.ceil(cote * painter.device().devicePixelRatioF())

    painter.save()
    painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
    for i, trait in enumerate(traits):
        if trait.valeur is None:
            continue
        place = QRectF(
            zone.left() + (i + 0.5) * pas - cote / 2,
            zone.center().y() - cote / 2,
            cote,
            cote,
        )
        image = image_trait(
            trait.theme, trait.valeur, pixels, None if trait.en_couleurs else eteinte
        )
        painter.drawImage(place, image, QRectF(image.rect()))
    painter.restore()
