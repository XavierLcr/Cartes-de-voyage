################################################################################
# Projet de cartes de voyage                                                   #
# _3_Calculs/                                                                  #
# 3.6 – Coloriage des lieux visités : drapeaux, dessins et nombre de visites   #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import random
from collections import Counter
from functools import lru_cache

import numpy as np
import shapely
from matplotlib.patches import PathPatch
from matplotlib.path import Path
from PIL import Image
from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QColor,
    QFont,
    QFontMetricsF,
    QGuiApplication,
    QImage,
    QPainter,
    QPen,
)

from _0_Utilitaires._0_2_fonctions_graphiques import recuperer_drapeau, rgb_to_hex
from _4_Interface._4_4_Icones_pays._4_4_000_charger_icone_pays import (
    charger_icone_pays,
    dessiner_icone_pays,
)

# Choix de la liste des teintes qui ne sont pas de simples teintes
COULEUR_DRAPEAU = "Couleurs du drapeau"
TEINTE_DRAPEAU = "Couleurs du drapeau (nuances)"
DRAPEAUX = "Drapeaux des pays"
DESSINS = "Dessins des pays"
VISITES = "Nombre de visites"

COLORIAGES = (COULEUR_DRAPEAU, TEINTE_DRAPEAU, DRAPEAUX, DESSINS, VISITES)

# Nombre de visites à partir duquel une couleur s'applique, du clair au foncé
PALIERS_VISITES = {
    1: "#C2AAEF",
    2: "#A582E5",
    3: "#8351D1",
    5: "#5B29A5",
    10: "#351569",
}

# Déformation admise pour remplir un territoire : 0 pour aucune (l'image est alors
# rognée), 1 pour une image étirée qui reste entière
SOUPLESSE = {DRAPEAUX: 0.6, DESSINS: 0.3}

# Côté maximal, en pixels, d'un dessin : au-delà, il est agrandi
COTE_MAX_DESSIN = 4096

# En dessous de cette taille, en pixels, une île prend une couleur unie
TAILLE_MIN_IMAGE = 5


# 1 -- Nombre de visites -------------------------------------------------------


## 1.1 -- Comptage -------------------------------------------------------------


def compter_visites(voyages: dict, departements) -> Counter:
    """
    Compte les voyages (et lieux de vie) passés par chaque territoire.

    Les clefs sont de la forme (pays, granularité, territoire). Un voyage dans
    plusieurs départements d'une région ne compte qu'une fois pour cette région.

    departements : table des départements, pour retrouver leur région.
    """

    noms = ["name_0", "name_2"]
    pays_detailles = {
        pays for voyage in voyages.values() for pays in voyage.get("granu_2") or {}
    }
    regions = {}
    if pays_detailles:
        table = departements[departements["name_0"].isin(pays_detailles)]
        regions = dict(zip(zip(*(table[nom] for nom in noms)), table["name_1"]))

    compteur = Counter()
    for voyage in voyages.values():
        lieux = set()
        for granularite in (1, 2):
            for pays, noms_lieux in (voyage.get(f"granu_{granularite}") or {}).items():
                lieux.add((pays, 0, pays))
                for lieu in noms_lieux or []:
                    lieux.add((pays, granularite, lieu))
                    if (pays, lieu) in regions and granularite == 2:
                        lieux.add((pays, 1, regions[pays, lieu]))
        compteur.update(lieux)

    return compteur


## 1.2 -- Couleur d'un nombre de visites ---------------------------------------


def palier_visites(nombre: int) -> int:
    """Donne le palier d'un nombre de visites."""

    return max(palier for palier in PALIERS_VISITES if palier <= max(1, nombre))


# 2 -- Images des pays ---------------------------------------------------------


## 2.1 -- Drapeau --------------------------------------------------------------


@lru_cache(maxsize=3)
def charger_drapeau(chemin: str, pays: str) -> Image.Image | None:
    """Charge le drapeau d'un pays ; les derniers utilisés restent en mémoire."""

    return recuperer_drapeau(chemin=chemin, pays=pays)


@lru_cache(maxsize=None)
def couleurs_drapeau(chemin: str, pays: str) -> tuple[list, list]:
    """
    Donne des couleurs d'un drapeau, sans le blanc, invisible sur les cartes.

    La seconde liste n'a que les couleurs vives : le noir et le gris n'ont pas de
    teinte. Une couleur y figure autant de fois qu'elle occupe de place.
    """

    drapeau = charger_drapeau(chemin, pays)
    if drapeau is None:
        return [], []

    reduit = drapeau.resize((90, 60), Image.Resampling.NEAREST)
    pixels = np.asarray(reduit).reshape(-1, 3).astype(int)
    colores = pixels[pixels.min(axis=1) < 235]
    vives = colores[np.ptp(colores, axis=1) > 50]
    return tuple([tuple(couleur) for couleur in x.tolist()] for x in (colores, vives))


## 2.2 -- Dessin ---------------------------------------------------------------


@lru_cache(maxsize=1)
def _preparer_qt():
    """Ouvre une application Qt, sans fenêtre, si le programme n'en a pas."""

    return QGuiApplication.instance() or QGuiApplication([])


def _vers_pil(image: QImage) -> Image.Image:
    """Convertit une image de Qt."""

    image = image.convertToFormat(QImage.Format.Format_RGBA8888)
    octets = image.constBits().asstring(image.sizeInBytes())
    return Image.frombuffer("RGBA", (image.width(), image.height()), octets)


@lru_cache(maxsize=8)
def dessiner_pays(pays: str, cote: int) -> Image.Image | None:
    """Dessine un pays dans une image carrée."""

    fonction = charger_icone_pays(pays)
    if fonction is None:
        return None

    _preparer_qt()
    image = QImage(cote, cote, QImage.Format.Format_RGB32)
    image.fill(QColor("#FFFFFF"))
    painter = QPainter(image)
    painter.setRenderHints(
        QPainter.RenderHint.Antialiasing | QPainter.RenderHint.SmoothPixmapTransform
    )

    # Certains dessins fixent le hasard, qui sert aussi aux couleurs de la carte.
    hasard = random.getstate()
    try:
        # Un peu plus grand que l'image, pour ne pas montrer les bords du dessin
        zone = QRectF(0, 0, cote, cote).adjusted(
            -cote * 0.015, -cote * 0.015, cote * 0.015, cote * 0.015
        )
        dessiner_icone_pays(painter, zone, fonction)
    finally:
        painter.end()
        random.setstate(hasard)

    return _vers_pil(image).convert("RGB")


## 2.3 -- Choix de l'image -----------------------------------------------------


def image_du_pays(
    coloriage: str, pays: str, chemin_drapeaux: str, cote: int
) -> Image.Image | None:
    """Donne le drapeau ou le dessin d'un pays, en au moins `cote` pixels."""

    if coloriage == DRAPEAUX:
        return charger_drapeau(chemin_drapeaux, pays)

    # Peu de tailles différentes, pour réutiliser un même dessin
    taille = 256
    while taille < min(cote, COTE_MAX_DESSIN):
        taille *= 2
    return dessiner_pays(pays, taille)


@lru_cache(maxsize=None)
def couleur_du_pays(coloriage: str, pays: str, chemin_drapeaux: str) -> str | None:
    """Donne la couleur principale de l'image d'un pays, pour ses petites îles."""

    image = image_du_pays(coloriage, pays, chemin_drapeaux, cote=256)
    if image is None:
        return None

    couleurs = image.resize((60, 60)).quantize(6).convert("RGB").getcolors()
    return rgb_to_hex(max(couleurs, key=lambda x: x[0] * (40 + np.ptp(x[1])))[1])


# 3 -- Remplissage des territoires ---------------------------------------------


## 3.1 -- Îles à réunir sous une même image ------------------------------------


def regrouper_morceaux(morceaux) -> list:
    """
    Réunit les morceaux voisins d'un territoire, chaque groupe ayant son image.

    La Corse partage ainsi le drapeau du continent, alors qu'Hawaï et l'Alaska
    ont le leur.
    """

    bornes = shapely.bounds(morceaux)
    restants = np.ones(len(morceaux), dtype=bool)
    surfaces = shapely.area(morceaux)
    groupes = []

    while restants.any():
        principal = np.argmax(np.where(restants, surfaces, -1))
        a, b, c, d = bornes[principal]
        groupe = np.zeros(len(morceaux), dtype=bool)
        groupe[principal] = True
        ecart = 0.2 * max(c - a, d - b)

        # Le groupe s'étend de proche en proche
        while True:
            proches = (
                restants
                & (bornes[:, 0] <= c + ecart)
                & (bornes[:, 2] >= a - ecart)
                & (bornes[:, 1] <= d + ecart)
                & (bornes[:, 3] >= b - ecart)
            )
            if (proches == groupe).all():
                break
            groupe = proches
            a, b = bornes[groupe][:, :2].min(axis=0)
            c, d = bornes[groupe][:, 2:].max(axis=0)

        groupes.append(morceaux[groupe])
        restants &= ~groupe

    return groupes


## 3.2 -- Partie de l'image à montrer ------------------------------------------


def rogner_image(
    image: Image.Image, largeur: float, hauteur: float, pixels: int, souplesse: float
) -> Image.Image:
    """
    Adapte une image aux proportions d'un territoire.

    Elle est un peu étirée, puis rognée de façon égale des deux côtés.
    pixels : largeur de l'image demandée.
    """

    voulu, actuel = largeur / hauteur, image.width / image.height
    etire = actuel * (voulu / actuel) ** souplesse
    part_x, part_y = min(1, voulu / etire), min(1, etire / voulu)

    marge_x = image.width * (1 - part_x) / 2
    marge_y = image.height * (1 - part_y) / 2
    return image.resize(
        (max(1, pixels), max(1, round(pixels / voulu))),
        resample=Image.Resampling.LANCZOS,
        box=(marge_x, marge_y, image.width - marge_x, image.height - marge_y),
    )


## 3.3 -- Ajout des images sur la carte ----------------------------------------


def _chemin_decoupe(morceaux) -> Path:
    """Contour des morceaux, trous compris, pour découper une image."""

    # Les trous tournent dans l'autre sens que le contour
    morceaux = shapely.normalize(morceaux)
    anneaux = [
        np.asarray(anneau.coords)
        for morceau in morceaux
        for anneau in (morceau.exterior, *morceau.interiors)
    ]
    return Path.make_compound_path(*(Path(x, closed=True) for x in anneaux))


def remplir_territoires(
    ax, gdf, coloriage: str, chemin_drapeaux: str, pixel: float
) -> None:
    """
    Remplit chaque territoire de la table avec le drapeau ou le dessin du pays.

    pixel : taille d'un pixel de l'image, dans les coordonnées de la carte.
    """

    for pays, forme in zip(gdf["Pays"], gdf.geometry):
        for groupe in regrouper_morceaux(shapely.get_parts(forme)):
            xmin, ymin, xmax, ymax = shapely.total_bounds(groupe)
            largeur, hauteur = xmax - xmin, ymax - ymin
            if min(largeur, hauteur) < TAILLE_MIN_IMAGE * pixel:
                continue

            image = image_du_pays(
                coloriage=coloriage,
                pays=pays,
                chemin_drapeaux=chemin_drapeaux,
                cote=int(max(largeur, hauteur) / pixel),
            )
            if image is None:
                continue

            pixels = min(round(largeur / pixel), 2 * max(image.size))
            dessin = ax.imshow(
                np.asarray(
                    rogner_image(
                        image=image,
                        largeur=largeur,
                        hauteur=hauteur,
                        pixels=pixels,
                        souplesse=SOUPLESSE[coloriage],
                    )
                ),
                extent=(xmin, xmax, ymin, ymax),
                zorder=1.5,
                aspect="auto",
                interpolation="bilinear",
            )
            dessin.set_clip_path(
                PathPatch(_chemin_decoupe(groupe), transform=ax.transData)
            )


# 4 -- Légende du nombre de visites --------------------------------------------


def dessiner_legende(titre: str, maximum: int, largeur: int) -> Image.Image:
    """
    Dessine la légende : une couleur par palier, jusqu'au plus grand utilisé.

    Qt est préféré à Matplotlib, qui n'écrit ni l'arabe ni l'hindi correctement.

    maximum : plus grand nombre de visites de la carte.
    largeur : largeur de l'image, en pixels.
    """

    _preparer_qt()
    paliers = [x for x in PALIERS_VISITES if x <= max(1, maximum)]
    suivants = [*list(PALIERS_VISITES)[1:], None]
    textes = []
    for palier, suivant in zip(PALIERS_VISITES, suivants):
        if suivant is None:
            textes.append(f"{palier}+")
        else:
            textes.append(
                f"{palier}" if suivant == palier + 1 else f"{palier}–{suivant - 1}"
            )

    # Mesures pour une largeur de 300, agrandies ensuite
    echelle = largeur / 300
    hauteur = 92
    image = QImage(
        largeur, round(hauteur * echelle), QImage.Format.Format_ARGB32_Premultiplied
    )
    image.fill(Qt.GlobalColor.transparent)
    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.scale(echelle, echelle)

    painter.setPen(QPen(QColor(70, 78, 110, 90), 1))
    painter.setBrush(QColor(255, 255, 255, 235))
    painter.drawRoundedRect(QRectF(1, 1, 298, hauteur - 2), 10, 10)

    # Titre, réduit s'il est long dans cette langue
    police = QFont("Nunito")
    police.setWeight(QFont.Weight.DemiBold)
    police.setPixelSize(20)
    while (
        QFontMetricsF(police).horizontalAdvance(titre) > 268 and police.pixelSize() > 9
    ):
        police.setPixelSize(police.pixelSize() - 1)
    painter.setFont(police)
    painter.setPen(QColor("#2C2C2C"))
    painter.drawText(QRectF(10, 7, 280, 26), Qt.AlignmentFlag.AlignCenter, titre)

    # Couleurs et nombres
    police.setPixelSize(17)
    painter.setFont(police)
    pas = 268 / len(PALIERS_VISITES)
    depart = QPointF(150 - pas * len(paliers) / 2, 38)
    for i, (palier, texte) in enumerate(zip(paliers, textes)):
        x = depart.x() + i * pas
        painter.setPen(QPen(QColor(0, 0, 0, 110), 0.8))
        painter.setBrush(QColor(PALIERS_VISITES[palier]))
        painter.drawRoundedRect(QRectF(x + 5, depart.y(), pas - 10, 20), 4, 4)
        painter.setPen(QColor("#2C2C2C"))
        painter.drawText(
            QRectF(x - 4, depart.y() + 21, pas + 8, 24),
            Qt.AlignmentFlag.AlignCenter,
            texte,
        )
    painter.end()

    return _vers_pil(image)


def placer_legende(ax, image: Image.Image, limites: tuple, gdf, gdf_monde) -> None:
    """Pose la légende dans le coin qui cache le moins de terres."""

    xmin, xmax, ymin, ymax = limites
    marge = 0.015 * max(xmax - xmin, ymax - ymin)
    largeur = 0.2 * max(xmax - xmin, 0.8 * (ymax - ymin))
    largeur = min(largeur, 0.45 * (xmax - xmin))
    hauteur = largeur * image.height / image.width

    grille = np.meshgrid(np.linspace(0, largeur, 12), np.linspace(0, hauteur, 6))

    def cachees(table, x, y) -> int:
        """Compte les points de la légende sur des terres, et les îles cachées."""

        if table is None or len(table) == 0:
            return 0
        morceaux = shapely.get_parts(np.array(table.geometry))
        a, b, c, d = shapely.bounds(morceaux).T
        dessous = (a < x + largeur) & (c > x) & (b < y + hauteur) & (d > y)
        iles = dessous & (c - a < largeur / 2) & (d - b < hauteur)
        points = shapely.contains_xy(
            morceaux[dessous][:, None], x + grille[0].ravel(), y + grille[1].ravel()
        )
        return int(points.sum()) + min(20, int(iles.sum()))

    coins = [
        (x, y)
        for y in (ymin + marge, ymax - marge - hauteur)
        for x in (xmin + marge, xmax - marge - largeur)
    ]
    x, y = min(coins, key=lambda c: 20 * cachees(gdf, *c) + cachees(gdf_monde, *c))

    ax.imshow(
        np.asarray(image),
        extent=(x, x + largeur, y, y + hauteur),
        zorder=6,
        aspect="auto",
    )
