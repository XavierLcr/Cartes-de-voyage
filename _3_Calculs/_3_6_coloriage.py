################################################################################
# Projet de cartes de voyage                                                   #
# _3_Calculs                                                                   #
# 3.6 – Coloriage des lieux visités : drapeaux, dessins et nombre de visites   #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import random
from collections import Counter
from functools import lru_cache

import numpy as np
import shapely
from matplotlib.collections import PathCollection
from matplotlib.patches import PathPatch
from matplotlib.path import Path
from matplotlib.transforms import Bbox, TransformedBbox
from PIL import Image, ImageChops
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

from _0_Utilitaires._0_07_voyages import table_pays_visites
from _0_Utilitaires._0_02_couleurs import rgb_to_hex
from _0_Utilitaires._0_24_images import recuperer_drapeau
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

# Nombres de visites à partir desquels la nuance suivante s'applique
PALIERS_VISITES = (1, 2, 3, 5, 10)

# Nuance de chaque palier, du clair au foncé. Celle du milieu est la couleur du
# continent dans toute l'interface (COULEURS_CONTINENTS).
NUANCES_CONTINENTS = {
    "North America": ("#97BAFC", "#608DE4", "#2F60C4", "#123C95", "#031F60"),
    "South America": ("#9ACFAB", "#64AD7F", "#2E8B57", "#006134", "#00391C"),
    "Europe": ("#C9ABEA", "#A37ACD", "#7D4BAA", "#582A7E", "#351250"),
    "Africa": ("#F0C28E", "#E1A257", "#CC841C", "#8F5800", "#573300"),
    "Asia": ("#F8A69B", "#E07368", "#BF433B", "#8D1D1A", "#590306"),
    "Oceania": ("#93CACF", "#58A7AE", "#0F838C", "#005960", "#003439"),
    "Antarctica": ("#B8C5D4", "#91A3B7", "#6E8299", "#47586C", "#273341"),
}

# Continent dont les nuances, grises, servent aux pays sans continent
CONTINENT_INCONNU = "Antarctica"

# Déformation admise pour remplir un territoire : 0 pour aucune (l'image est alors
# rognée), 1 pour une image étirée qui reste entière
SOUPLESSE = {DRAPEAUX: 0.6, DESSINS: 0.3}

# Côté maximal, en pixels, d'un dessin : au-delà, il est agrandi
COTE_MAX_DESSIN = 4096

# Plis des drapeaux : écart entre deux plis, en part de la largeur, et noirceur
PAS_PLIS = 0.09
FORCE_PLIS = 0.16

# En dessous de cette taille, en pixels, une île prend une couleur unie
TAILLE_MIN_IMAGE = 5


# 1 -- Nombre de visites -------------------------------------------------------


## 1.1 -- Région de chaque département -----------------------------------------


def regions_des_departements(pays, departements) -> dict:
    """
    Donne la région de chaque département, désigné par (pays, département).

    pays : pays utiles ; la table des départements n'est pas lue sans eux.
    """

    if not pays:
        return {}

    table = departements[departements["name_0"].isin(pays)]
    return dict(zip(zip(table["name_0"], table["name_2"]), table["name_1"]))


## 1.2 -- Comptage -------------------------------------------------------------


def compter_visites(voyages: dict, departements) -> Counter:
    """
    Compte les voyages (et lieux de vie) passés par chaque territoire.

    Les clefs sont de la forme (pays, granularité, territoire). Un voyage dans
    plusieurs départements d'une région ne compte qu'une fois pour cette région.

    departements : table des départements, pour retrouver leur région.
    """

    regions = regions_des_departements(
        pays={
            pays for voyage in voyages.values() for pays in voyage.get("granu_2") or {}
        },
        departements=departements,
    )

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


## 1.3 -- Couleur d'un nombre de visites ---------------------------------------


def continents_des_pays(regions_monde: dict) -> dict:
    """
    Donne le continent de chaque pays, qui fixe sa couleur.

    Un pays peut figurer dans plusieurs listes : même choix que dans les onglets.
    """

    table = table_pays_visites(dict_granu={}, continents=regions_monde, palette={})
    return dict(zip(table["pays"], table["continent"]))


def palier_visites(nombre: int) -> int:
    """Donne le rang du palier d'un nombre de visites."""

    return sum(palier <= max(1, nombre) for palier in PALIERS_VISITES) - 1


def couleur_visites(continent: str | None, nombre: int) -> str:
    """Donne la nuance d'un continent pour un nombre de visites."""

    nuances = NUANCES_CONTINENTS.get(continent, NUANCES_CONTINENTS[CONTINENT_INCONNU])
    return nuances[palier_visites(nombre)]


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
def preparer_qt():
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

    preparer_qt()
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
    ont le leur. Un groupe est donné par les numéros de ses morceaux.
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

        groupes.append(np.flatnonzero(groupe))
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


## 3.3 -- Plis d'un drapeau ----------------------------------------------------


def onduler(image: Image.Image) -> Image.Image:
    """
    Ombre un drapeau comme un tissu, avec de légers plis en biais.

    Une région tombée dans une bande blanche se distingue ainsi de la mer.
    """

    largeur = 400
    hauteur = max(1, round(largeur * image.height / image.width))
    x, y = np.meshgrid(np.arange(largeur), np.arange(hauteur))
    phase = 2 * np.pi * (x + 0.35 * y) / (largeur * PAS_PLIS)
    phase += 0.9 * np.sin(2 * np.pi * y / (largeur * 0.31))
    ombre = Image.fromarray(
        (255 * (1 - FORCE_PLIS * (0.5 + 0.5 * np.sin(phase)))).astype(np.uint8)
    ).resize(image.size, Image.Resampling.BICUBIC)
    return ImageChops.multiply(image, Image.merge("RGB", [ombre] * 3))


## 3.4 -- Ajout des images sur la carte ----------------------------------------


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
    Remplit les territoires visités avec le drapeau ou le dessin de leur pays.

    L'image s'étend sur tout le niveau au-dessus du territoire, comme une carte à
    gratter : les régions d'un pays se partagent une image, et les départements
    ont celle de leur région (colonne « region »). Seuls les lieux visités en
    montrent leur partie.

    Une île trop petite, ou un pays sans image, garde sa couleur unie.

    gdf : tous les territoires de la carte, visités ou non.
    pixel : taille d'un pixel de l'image, dans les coordonnées de la carte.
    """

    visites = gdf[gdf["visite"].astype(bool)]
    for pays, region in dict.fromkeys(zip(visites["Pays"], visites["region"])):
        ensemble = gdf[gdf["Pays"] == pays]
        if region:
            ensemble = ensemble[ensemble["region"] == region]
        morceaux, lignes = shapely.get_parts(
            np.array(ensemble.geometry), return_index=True
        )
        montres = ensemble["visite"].astype(bool) & (ensemble["region"] == region)
        montres = montres.to_numpy()[lignes]

        unis = []
        for groupe in regrouper_morceaux(morceaux):
            visibles = morceaux[groupe[montres[groupe]]]
            if len(visibles) == 0:
                continue
            xmin, ymin, xmax, ymax = shapely.total_bounds(morceaux[groupe])
            largeur, hauteur = xmax - xmin, ymax - ymin
            image = None
            if min(largeur, hauteur) >= TAILLE_MIN_IMAGE * pixel:
                image = image_du_pays(
                    coloriage=coloriage,
                    pays=pays,
                    chemin_drapeaux=chemin_drapeaux,
                    cote=int(max(largeur, hauteur) / pixel),
                )
            if image is None:
                unis.append(groupe[montres[groupe]])
                continue

            image = rogner_image(
                image=image,
                largeur=largeur,
                hauteur=hauteur,
                pixels=min(round(largeur / pixel), 2 * max(image.size)),
                souplesse=SOUPLESSE[coloriage],
            )
            if coloriage == DRAPEAUX:
                image = onduler(image)

            dessin = ax.imshow(
                np.asarray(image),
                extent=(xmin, xmax, ymin, ymax),
                zorder=1.5,
                aspect="auto",
                interpolation="bilinear",
            )
            dessin.set_clip_path(
                PathPatch(_chemin_decoupe(visibles), transform=ax.transData)
            )

            # Le reste de l'image n'est pas calculé
            a, b, c, d = shapely.total_bounds(visibles)
            bord = 2 * pixel
            dessin.set_clip_box(
                TransformedBbox(
                    Bbox.from_extents(a - bord, b - bord, c + bord, d + bord),
                    ax.transData,
                )
            )

        if unis:
            unis = np.concatenate(unis)
            ax.add_collection(
                PathCollection(
                    [_chemin_decoupe(morceaux[[i]]) for i in unis],
                    facecolors=ensemble["couleur"].to_numpy()[lignes[unis]],
                    edgecolors="none",
                    zorder=1.5,
                ),
                autolim=False,
            )


# 4 -- Légende du nombre de visites --------------------------------------------


def dessiner_legende(
    titre: str, maximum: int, continents: list, largeur: int
) -> Image.Image:
    """
    Dessine la légende : une colonne par palier, jusqu'au plus grand utilisé, et
    une ligne par continent. La carte suffit à reconnaître les continents.

    Qt est préféré à Matplotlib, qui n'écrit ni l'arabe ni l'hindi correctement.

    maximum : plus grand nombre de visites de la carte.
    continents : continents visités sur la carte.
    largeur : largeur de l'image, en pixels.
    """

    preparer_qt()
    nombre_paliers = palier_visites(maximum) + 1
    textes = []
    for palier, suivant in zip(PALIERS_VISITES, (*PALIERS_VISITES[1:], None)):
        if suivant is None:
            textes.append(f"{palier}+")
        else:
            textes.append(
                f"{palier}" if suivant == palier + 1 else f"{palier}–{suivant - 1}"
            )

    # Mesures pour une largeur de 300, agrandies ensuite
    lignes = [nom for nom in NUANCES_CONTINENTS if nom in continents]
    lignes = lignes or [CONTINENT_INCONNU]
    case, ecart = (20, 0) if len(lignes) == 1 else (13, 3)
    echelle = largeur / 300
    hauteur = 72 - ecart + len(lignes) * (case + ecart)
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
    depart = QPointF(150 - pas * nombre_paliers / 2, 38)
    for i, texte in enumerate(textes[:nombre_paliers]):
        x = depart.x() + i * pas
        painter.setPen(QPen(QColor(0, 0, 0, 110), 0.8))
        for j, continent in enumerate(lignes):
            painter.setBrush(QColor(NUANCES_CONTINENTS[continent][i]))
            painter.drawRoundedRect(
                QRectF(x + 5, depart.y() + j * (case + ecart), pas - 10, case), 4, 4
            )
        painter.setPen(QColor("#2C2C2C"))
        painter.drawText(
            QRectF(x - 4, hauteur - 33, pas + 8, 24),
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

    def preparer(table) -> tuple:
        """Donne les morceaux d'une table, leur ligne et leurs bornes."""

        if table is None or len(table) == 0:
            return np.array([]), np.array([], dtype=int), np.zeros((4, 0))
        morceaux, lignes = shapely.get_parts(
            np.array(table.geometry), return_index=True
        )
        return morceaux, lignes, shapely.bounds(morceaux).T

    def terres_cachees(morceaux, bornes, x: float, y: float) -> float:
        """Compte les points de la légende sur des terres, puis les îles."""

        a, b, c, d = bornes
        dessous = (a < x + largeur) & (c > x) & (b < y + hauteur) & (d > y)
        points = shapely.contains_xy(
            morceaux[dessous][:, None], x + grille[0].ravel(), y + grille[1].ravel()
        )

        # Une île passe entre les points : elle compte selon sa taille
        tailles = np.maximum(c - a, d - b)[dessous] / (largeur / 12)
        return points.sum() + np.minimum(1, tailles).sum()

    def visites_cachees(lignes, bornes, x: float, y: float) -> float:
        """Nombre de lieux visités que cache la légende, même en partie."""

        a, b, c, d = bornes
        surfaces = (c - a) * (d - b)
        communes = np.clip(np.minimum(c, x + largeur) - np.maximum(a, x), 0, None)
        communes *= np.clip(np.minimum(d, y + hauteur) - np.maximum(b, y), 0, None)
        totales = np.bincount(lignes, weights=surfaces)
        return (
            np.bincount(lignes, weights=communes) / np.maximum(totales, 1e-12)
        ).sum()

    coins = [
        (x, y)
        for y in (ymin + marge, ymax - marge - hauteur)
        for x in (xmin + marge, xmax - marge - largeur)
    ]

    # Les lieux visités comptent avant tout, puis les autres terres de la carte
    _, lignes_visites, bornes_visites = preparer(gdf[gdf["visite"].astype(bool)])
    terres, _, bornes = preparer(gdf)
    autres, _, bornes_autres = preparer(gdf_monde)
    x, y = min(
        coins,
        key=lambda coin: 1000 * visites_cachees(lignes_visites, bornes_visites, *coin)
        + 20 * terres_cachees(terres, bornes, *coin)
        + terres_cachees(autres, bornes_autres, *coin),
    )

    ax.imshow(
        np.asarray(image),
        extent=(x, x + largeur, y, y + hauteur),
        zorder=6,
        aspect="auto",
    )
