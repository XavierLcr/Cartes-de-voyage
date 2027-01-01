################################################################################
# Projet de cartes de voyage                                                   #
# _3_Calculs/                                                                  #
# 3.7 – Repères posés sur les cartes : noms et cercles des petites îles        #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import re
from functools import lru_cache
from itertools import combinations

import numpy as np
import shapely
from matplotlib.collections import PathCollection, PolyCollection
from matplotlib.colors import to_hex, to_rgb
from matplotlib.path import Path
from PyQt6.QtCore import QPointF
from PyQt6.QtGui import QFont, QFontMetricsF, QPainterPath

from _0_Utilitaires._0_2_fonctions_graphiques import (
    ENCRE,
    transformer_couleur_texte,
)
from _3_Calculs._3_6_coloriage import preparer_qt

# Les tailles sont en points typographiques : il y en a 72 dans un pouce de la
# carte, qui en fait près de 8 de large.

# Noms : police, taille maximale et nombre de lignes au plus
POLICE_NOMS = "Lucida Handwriting"
TAILLE_MAX_NOM = 12
LIGNES_MAX_NOM = 4

# Un nom plus petit, en pixels de l'image, ne se lirait pas même en zoomant
PIXELS_MIN_NOM = 9

# Hauteur d'une ligne, et espace libre autour d'un nom, en parts de sa taille
INTERLIGNE = 1.15
MARGE_NOM = 0.45

# Un nom peut déborder un peu d'un territoire aux bords découpés
PART_DANS_TERRITOIRE = 0.95

# Finesse de la grille où l'on cherche la place d'un nom
CASES = 56

# Un territoire visité plus petit est entouré d'un cercle, de ce rayon au moins
TAILLE_VISIBLE = 4
RAYON_CERCLE = 2.3
EPAISSEUR_CERCLE = 0.5

# Un pays qui occupe moins de place, en points carrés, est minuscule
SURFACE_MINUSCULE = 4

# Deux îles plus proches partagent un cercle : un archipel n'en a que quelques-uns.
# Celles de deux pays doivent l'être bien plus, comme aux Antilles.
ECART_ILES = 7.5
ECART_PAYS = 2

# Taille du nom écrit sous un cercle
TAILLE_NOM_ILE = 5


# 1 -- Noms des territoires ----------------------------------------------------


## 1.1 -- Découpage en lignes --------------------------------------------------


# Mesures et tracés se font à cette taille, puis sont mis à l'échelle
TAILLE_REFERENCE = 100


@lru_cache(maxsize=1)
def _police() -> QFont:
    """Police des noms ; Qt la complète pour les alphabets qu'elle ne connaît pas."""

    preparer_qt()
    police = QFont(POLICE_NOMS)
    police.setPixelSize(TAILLE_REFERENCE)
    return police


@lru_cache(maxsize=None)
def couper_nom(nom: str) -> tuple:
    """
    Donne les façons d'écrire un nom sur une ou plusieurs lignes.

    Pour chaque nombre de lignes, seule la coupure la plus étroite est gardée.
    Renvoie des triplets : lignes, largeur et hauteur, en parts de la taille.
    """

    mesurer = QFontMetricsF(_police()).horizontalAdvance
    morceaux = re.findall(r"[^\s-]+-?|-", nom) or [nom]

    # Une espace sépare deux morceaux, sauf après un trait d'union
    def reunir(debut: int, fin: int) -> str:
        texte = "".join(x if x.endswith("-") else f"{x} " for x in morceaux[debut:fin])
        return texte.strip()

    facons = []
    n = len(morceaux)
    for nombre in range(1, min(n, LIGNES_MAX_NOM) + 1):
        choix = []
        for coupures in combinations(range(1, n), nombre - 1):
            bords = (0, *coupures, n)
            lignes = tuple(map(reunir, bords, bords[1:]))
            choix.append((max(map(mesurer, lignes)) / TAILLE_REFERENCE, lignes))
        largeur, lignes = min(choix)
        facons.append((lignes, largeur + 2 * MARGE_NOM, nombre * INTERLIGNE))
    return tuple(facons)


## 1.2 -- Place d'un nom dans un territoire ------------------------------------


def placer_nom(polygone, nom: str, taille_min: float, taille_max: float):
    """
    Cherche où écrire un nom le plus grand possible dans un polygone.

    Renvoie ses lignes, sa taille et son centre, ou None s'il n'a pas la place.
    Les tailles sont dans les coordonnées du polygone. La taille maximale ne sert
    qu'à la fin : un nom qu'elle réduit garde de l'espace autour de lui.
    """

    xmin, ymin, xmax, ymax = polygone.bounds
    largeur, hauteur = xmax - xmin, ymax - ymin
    facons = [
        (min(largeur / l, hauteur / h), lignes, l, h)
        for lignes, l, h in couper_nom(nom)
    ]
    if max(facons)[0] < taille_min:
        return None

    # Nombre de cases du territoire au-dessus et à gauche de chaque point
    case = max(largeur, hauteur) / CASES
    x = np.arange(xmin + case / 2, xmax, case)
    y = np.arange(ymin + case / 2, ymax, case)
    shapely.prepare(polygone)
    dedans = shapely.contains_xy(polygone, *np.meshgrid(x, y))
    sommes = np.pad(dedans.cumsum(axis=0).cumsum(axis=1), ((1, 0), (1, 0)))
    centre = shapely.get_coordinates(polygone.centroid)[0]

    # De la plus grande taille à la plus petite, pour chaque façon de le couper
    meilleur, resultat = taille_min, None
    for taille, lignes, l, h in facons:
        while taille >= meilleur:
            nx, ny = (max(1, round(taille * cote / case)) for cote in (l, h))
            if nx <= len(x) and ny <= len(y):
                pleines = (
                    sommes[ny:, nx:]
                    - sommes[:-ny, nx:]
                    - sommes[ny:, :-nx]
                    + sommes[:-ny, :-nx]
                )
                possibles = np.argwhere(pleines >= PART_DANS_TERRITOIRE * nx * ny)
                if len(possibles):
                    # La place la plus proche du centre du territoire
                    points = np.column_stack(
                        [
                            xmin + (possibles[:, 1] + nx / 2) * case,
                            ymin + (possibles[:, 0] + ny / 2) * case,
                        ]
                    )
                    point = points[np.hypot(*(points - centre).T).argmin()]
                    meilleur = taille * 1.05
                    resultat = lignes, min(taille, taille_max), point
                    break
            taille *= 0.93

    return resultat


## 1.3 -- Tracé d'un nom -------------------------------------------------------


@lru_cache(maxsize=None)
def _tracer_lignes(lignes: tuple) -> Path | None:
    """
    Trace des lignes centrées sur l'origine, pour une taille de 1.

    Le texte devient un contour : Qt assemble les lettres de toutes les langues, ce
    que Matplotlib ne sait pas faire pour l'arabe ou l'hindi.
    """

    police = _police()
    metriques = QFontMetricsF(police)
    trace = QPainterPath()
    for i, ligne in enumerate(lignes):
        hauteur = (i - (len(lignes) - 1) / 2) * INTERLIGNE * TAILLE_REFERENCE
        trace.addText(
            QPointF(
                -metriques.horizontalAdvance(ligne) / 2,
                hauteur + metriques.capHeight() / 2,
            ),
            police,
            ligne,
        )

    elements = [trace.elementAt(i) for i in range(trace.elementCount())]
    if not elements:
        return None
    codes = {
        QPainterPath.ElementType.MoveToElement: Path.MOVETO,
        QPainterPath.ElementType.LineToElement: Path.LINETO,
        QPainterPath.ElementType.CurveToElement: Path.CURVE4,
        QPainterPath.ElementType.CurveToDataElement: Path.CURVE4,
    }
    return Path(
        np.array([(e.x, -e.y) for e in elements]) / TAILLE_REFERENCE,
        [codes[e.type] for e in elements],
    )


## 1.4 -- Écriture sur la carte ------------------------------------------------


def _dessiner_noms(ax, places: list, couleurs: list, contours: list, point: float):
    """
    Dessine des noms.

    places : lignes, taille et centre de chaque nom.
    contours : couleur du trait qui détache chaque nom du fond, ou None.
    """

    traces, encres, bords = [], [], []
    for (lignes, taille, centre), couleur, contour in zip(places, couleurs, contours):
        trace = _tracer_lignes(lignes)
        if trace is None:
            continue
        trace = Path(trace.vertices * taille + centre, trace.codes)
        traces.append(trace)
        encres.append(couleur)
        if contour is not None:
            bords.append((trace, contour, 0.14 * taille / point))

    if bords:
        fonds, teintes, epaisseurs = zip(*bords)
        ax.add_collection(
            PathCollection(
                fonds,
                facecolors="none",
                edgecolors=teintes,
                linewidths=epaisseurs,
                joinstyle="round",
                zorder=5,
            ),
            autolim=False,
        )
    if traces:
        ax.add_collection(
            PathCollection(traces, facecolors=encres, edgecolors="none", zorder=5.1),
            autolim=False,
        )


def cadre_du_nom(lignes: tuple, taille: float, centre):
    """Renvoie le rectangle occupé par un nom."""

    l = taille * max(couper_nom(ligne)[0][1] for ligne in lignes) / 2
    h = taille * INTERLIGNE * len(lignes) / 2
    return shapely.box(centre[0] - l, centre[1] - h, centre[0] + l, centre[1] + h)


def ecrire_noms(
    ax, gdf, noms: list, point: float, pixel: float, sur_image: bool
) -> list:
    """
    Écrit le nom de chaque territoire, aussi grand que sa place le permet.

    noms : nom à écrire pour chaque ligne de la table.
    point : taille d'un point typographique dans les coordonnées de la carte.
    pixel : taille d'un pixel de l'image, dans ces mêmes coordonnées.
    sur_image : les lieux visités portent un drapeau ou un dessin. Leur nom est
    écrit en blanc, avec un contour foncé, pour rester lisible.

    Renvoie le rectangle occupé par chaque nom écrit.
    """

    morceaux, lignes = shapely.get_parts(np.array(gdf.geometry), return_index=True)

    # Le nom va dans le plus grand morceau de chaque territoire
    ordre = np.lexsort((-shapely.area(morceaux), lignes))
    _, premiers = np.unique(lignes[ordre], return_index=True)
    principaux = morceaux[ordre[premiers]]

    places, couleurs, contours = [], [], []
    for polygone, nom, couleur, visite in zip(
        principaux, noms, gdf["couleur"], gdf["visite"]
    ):
        place = placer_nom(
            polygone=polygone,
            nom=str(nom),
            taille_min=PIXELS_MIN_NOM * pixel,
            taille_max=TAILLE_MAX_NOM * point,
        )
        if place is None:
            continue
        if couleur == "none":  # mer Caspienne, sur un fond transparent
            couleur = "#FFFFFF"
        detache = sur_image and visite
        places.append(place)
        couleurs.append("#FFFFFF" if detache else transformer_couleur_texte(couleur))
        contours.append(ENCRE if detache else None)

    _dessiner_noms(ax, places, couleurs, contours, point)
    return [cadre_du_nom(*place) for place in places]


# 2 -- Cercles autour des petites îles -----------------------------------------


def lister_pays_minuscules(gdf, point: float) -> set:
    """Donne les pays de la carte trop petits pour s'y voir, toutes régions réunies."""

    surfaces = gdf.geometry.area.groupby(gdf["Pays"].to_numpy()).sum()
    return set(surfaces.index[surfaces < SURFACE_MINUSCULE * point**2])


def reunir_proches(formes, ecart: float) -> list:
    """Réunit de proche en proche les formes voisines ; donne leurs numéros."""

    zones = shapely.get_parts(
        shapely.union_all(shapely.buffer(formes, ecart / 2, quad_segs=4))
    )
    numeros, rangs = shapely.STRtree(formes).query(zones, predicate="intersects")
    return [rangs[numeros == i] for i in range(len(zones))]


def reperer_petites_iles(gdf, gdf_monde, point: float) -> list:
    """
    Trouve les îles et les pays visités trop petits pour se voir sur la carte.

    Une petite région au milieu des terres n'en fait pas partie : Bruxelles n'est
    pas entourée, mais Malte et Monaco le sont.

    Renvoie des couples : contour arrondi qui entoure des îles proches, et rangs de
    leurs territoires dans la table, en commençant par celui de la plus grande.
    """

    morceaux, lignes = shapely.get_parts(np.array(gdf.geometry), return_index=True)
    a, b, c, d = shapely.bounds(morceaux).T
    grands = np.maximum(c - a, d - b) >= TAILLE_VISIBLE * point

    # Territoires dont aucun morceau ne se voit
    pays = gdf["Pays"].to_numpy()
    visites = gdf["visite"].to_numpy(dtype=bool)
    invisibles = ~np.isin(np.arange(len(gdf)), lignes[grands])
    petits_pays = np.isin(pays, list(lister_pays_minuscules(gdf, point)))
    candidats = (visites & invisibles)[lignes]
    if not candidats.any():
        return []

    # Terres autour, de la carte puis des pays qui n'en font pas partie
    autres = morceaux[~candidats]
    if gdf_monde is not None:
        voisins = gdf_monde[~gdf_monde["name_0"].isin(pays)]
        autres = np.concatenate([autres, shapely.get_parts(np.array(voisins.geometry))])

    # Des régions qui se touchent forment une même terre : si l'une d'elles est au
    # bord d'une autre terre, les autres le sont aussi, comme Paris.
    iles, lignes = morceaux[candidats], lignes[candidats]
    terres = shapely.get_parts(
        shapely.union_all(shapely.buffer(iles, 0.1 * point, quad_segs=2))
    )
    bordees, _ = shapely.STRtree(autres).query(
        terres, predicate="dwithin", distance=0.1 * point
    )
    _, touchees = shapely.STRtree(iles).query(
        terres[np.unique(bordees)], predicate="intersects"
    )
    enclavees = np.isin(lignes, lignes[touchees]) & ~petits_pays[lignes]
    iles, lignes = iles[~enclavees], lignes[~enclavees]
    if len(iles) == 0:
        return []

    # Réunion des îles proches d'un même pays, puis de celles de pays voisins
    archipels = []
    for nom in np.unique(pays[lignes]):
        siennes = np.flatnonzero(pays[lignes] == nom)
        archipels += [
            siennes[groupe]
            for groupe in reunir_proches(iles[siennes], ECART_ILES * point)
        ]
    enveloppes = np.array(
        [shapely.convex_hull(shapely.multipolygons(iles[x])) for x in archipels]
    )

    cercles = []
    for voisins in reunir_proches(enveloppes, ECART_PAYS * point):
        groupe = np.concatenate([archipels[i] for i in voisins])
        enveloppe = shapely.convex_hull(shapely.multipolygons(iles[groupe]))
        surfaces = shapely.area(iles[groupe])

        # Plusieurs petits territoires voisins peuvent se voir ensemble
        if surfaces.sum() >= (TAILLE_VISIBLE * point) ** 2:
            continue
        cercles.append(
            (
                shapely.buffer(enveloppe, RAYON_CERCLE * point, quad_segs=24),
                list(dict.fromkeys(lignes[groupe[np.argsort(-surfaces)]])),
            )
        )
    return cercles


def encres(fond: str) -> tuple[str, str]:
    """Donne la couleur des noms écrits sur la mer, puis celle de leur contour."""

    if fond != "none" and transformer_couleur_texte(fond) != "#2C2C2C":
        return "#FFFFFF", ENCRE
    return ENCRE, "#FFFFFF"


def detacher(couleur: str, encre: str) -> str:
    """Mélange une couleur à celle des noms, pour que le trait se voie sur la mer."""

    return to_hex(0.55 * np.array(to_rgb(couleur)) + 0.45 * np.array(to_rgb(encre)))


def choisir_noms(cercles: list, gdf, noms: list, noms_pays: list, point: float) -> list:
    """
    Choisit ce qui s'écrit près de chaque cercle, sous forme de lignes.

    Le nom du pays est préféré s'il est minuscule, ou si son île principale, petite
    elle aussi, touche le cercle : « Fidji » en dit plus que « Eastern », mais pas
    « Royaume-Uni » que « Orkney ». Un cercle autour de plusieurs pays les cite
    tous, ou les trois premiers.
    """

    pays = gdf["Pays"].to_numpy()
    minuscules = lister_pays_minuscules(gdf, point)

    choix = []
    for cercle, rangs in cercles:
        lignes = {}
        for rang in rangs:
            morceaux = shapely.get_parts(np.array(gdf.geometry[pays == pays[rang]]))
            principal = morceaux[shapely.area(morceaux).argmax()]
            entier = pays[rang] in minuscules or (
                principal.area < (2 * RAYON_CERCLE * point) ** 2
                and cercle.intersects(principal)
            )
            lignes[str((noms_pays if entier else noms)[rang])] = None
        lignes = tuple(lignes)
        choix.append(lignes if len(lignes) <= 3 else (*lignes[:3], "…"))
    return choix


def nommer_cercles(
    cercles: list,
    noms: list,
    limites: tuple,
    point: float,
    ecrits: list | None = None,
) -> list:
    """
    Cherche où écrire le nom des îles entourées, à côté de leur cercle.

    cercles : contour de chaque cercle.
    noms : lignes à écrire pour chaque cercle. Un archipel peut avoir plusieurs
    cercles : seul le plus grand porte alors son nom.
    limites : limites de la carte (xmin, xmax, ymin, ymax).
    ecrits : rectangles des noms déjà écrits sur la carte, à ne pas recouvrir.

    Renvoie les lignes, la taille et le centre de chaque nom.
    """

    xmin, xmax, ymin, ymax = limites
    taille = TAILLE_NOM_ILE * point
    occupes = [*cercles, *(ecrits or [])]
    places = {}
    for cercle, lignes in sorted(zip(cercles, noms), key=lambda x: -x[0].area):
        if lignes in places:
            continue
        a, b, c, d = cadre_du_nom(lignes, taille, (0, 0)).bounds
        l, h = c - a, d - b
        a, b, c, d = cercle.bounds
        x, y = (a + c) / 2, (b + d) / 2

        # Dessous de préférence, puis dessus, sur les côtés et enfin en biais
        for centre in (
            (x, b - h / 2),
            (x, d + h / 2),
            (c + l / 2, y),
            (a - l / 2, y),
            (c + l / 2, b - h / 2),
            (a - l / 2, b - h / 2),
            (c + l / 2, d + h / 2),
            (a - l / 2, d + h / 2),
        ):
            cadre = cadre_du_nom(lignes, taille, centre)
            gauche, bas, droite, haut = cadre.bounds
            dans_la_carte = (
                xmin <= gauche and droite <= xmax and ymin <= bas and haut <= ymax
            )
            libre = not any(
                cadre.intersection(occupe).area > 0.02 * cadre.area
                for occupe in occupes
            )
            if dans_la_carte and libre:
                places[lignes] = (lignes, taille, np.array(centre))
                occupes.append(cadre)
                break

    return list(places.values())


def entourer_petites_iles(
    ax,
    gdf,
    gdf_monde,
    point: float,
    limites: tuple,
    fond: str,
    noms: list | None,
    noms_pays: list,
    ecrits: list | None = None,
) -> None:
    """
    Entoure les petites îles visitées, et teinte l'intérieur du cercle.

    limites : limites de la carte (xmin, xmax, ymin, ymax).
    fond : couleur de la mer, « none » si elle est transparente.
    noms : nom de chaque ligne de la table, à écrire près des cercles, ou None.
    noms_pays : nom du pays de chaque ligne.
    ecrits : rectangles des noms déjà écrits sur la carte.
    """

    cercles = reperer_petites_iles(gdf=gdf, gdf_monde=gdf_monde, point=point)
    if not cercles:
        return

    encre, contour = encres(fond)
    contours = [shapely.get_coordinates(cercle) for cercle, _ in cercles]
    couleurs = [gdf["couleur"].iloc[rangs[0]] for _, rangs in cercles]

    # L'intérieur passe sous les terres, et le trait au-dessus
    ax.add_collection(
        PolyCollection(
            contours, facecolors=couleurs, edgecolors="none", alpha=0.45, zorder=0.5
        ),
        autolim=False,
    )
    ax.add_collection(
        PolyCollection(
            contours,
            facecolors="none",
            edgecolors=[detacher(couleur, encre) for couleur in couleurs],
            linewidths=EPAISSEUR_CERCLE,
            zorder=4.5,
        ),
        autolim=False,
    )

    if noms is None:
        return

    places = nommer_cercles(
        cercles=[cercle for cercle, _ in cercles],
        noms=choisir_noms(cercles, gdf, noms, noms_pays, point),
        limites=limites,
        point=point,
        ecrits=ecrits,
    )
    _dessiner_noms(
        ax,
        places=places,
        couleurs=[encre] * len(places),
        contours=[contour] * len(places),
        point=point,
    )
