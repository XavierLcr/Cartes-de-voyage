################################################################################
# Projet de cartes de voyage                                                   #
# _3_Calculs                                                                   #
# 3.5 – Centrage et projection des cartes                                      #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import geopandas as gpd
import numpy as np
import shapely
from pyproj import Transformer

# Mètres dans un degré : sur les cartes, les distances se comptent en degrés
METRES_PAR_DEGRE = 111_319.49

# La carte du monde s'arrête au détroit de Béring, entre la Russie et l'Alaska
LONGITUDE_COUPURE = -169
LONGITUDE_CENTRE_MONDE = LONGITUDE_COUPURE + 180

# Pays que cette coupure traverse : ils restent entiers, à droite ou à gauche
PAYS_ENTIERS = {"Russia": 1, "United States": -1}

# Écart admis avec les vrais contours, en pixels de l'image
PRECISION = 0.25

# Part des terres en dessous de laquelle un îlot non visité n'agrandit pas la carte
ILOT_NEGLIGEABLE = 2e-5

# Largeur de part et d'autre de la ligne de changement de date, en degrés, où les
# tables laissent des fentes entre les deux moitiés d'un territoire
LARGEUR_FENTES = 0.0025

# Une longue frontière droite est découpée, en degrés, pour suivre la courbure
PAS_MAXIMAL = 1.0


# 1 -- Outils sur les contours -------------------------------------------------


## 1.1 -- Décalage des longitudes ----------------------------------------------


def _decaler(formes, longitudes):
    """Déplace des formes vers l'est, chacune du nombre de degrés donné."""

    return shapely.set_coordinates(
        formes.copy(),
        shapely.get_coordinates(formes)
        + np.column_stack(
            [
                np.repeat(longitudes, shapely.get_num_coordinates(formes)),
                np.zeros(shapely.get_num_coordinates(formes).sum()),
            ]
        ),
    )


## 1.2 -- Séparation en morceaux d'un seul tenant ------------------------------


def _separer(formes, lignes):
    """Donne les polygones des formes, et la ligne de la table de chacun."""

    morceaux, origine = shapely.get_parts(formes, return_index=True)
    utiles = (shapely.get_type_id(morceaux) == 3) & ~shapely.is_empty(morceaux)
    return morceaux[utiles], np.asarray(lignes)[origine[utiles]]


## 1.3 -- Recollage des territoires coupés par la ligne de changement de date --


def _combler_fentes(a_l_est, a_l_ouest):
    """
    Donne de fins rectangles qui relient deux moitiés, de chaque côté de 180 degrés.

    Le bord des tables y est en escalier. Il est comblé seulement là où il y a de la
    terre juste avant et juste après la ligne.
    """

    def terres(formes, longitude: float):
        """Latitudes des terres à une longitude, sous forme de traits verticaux."""

        meridien = shapely.linestrings([(longitude, -90), (longitude, 90)])
        traits = shapely.union_all(shapely.intersection(formes, meridien))
        return shapely.transform(traits, lambda x: x * [0, 1])

    communes = shapely.get_parts(
        shapely.intersection(
            terres(a_l_est, 180 - LARGEUR_FENTES),
            terres(a_l_ouest, 180 + LARGEUR_FENTES),
        )
    )
    _, sud, _, nord = shapely.bounds(communes).T
    return shapely.box(180 - LARGEUR_FENTES, sud, 180 + LARGEUR_FENTES, nord)


def _recoller(morceaux, lignes):
    """
    Réunit les morceaux d'un territoire coupés net à 180 degrés.

    Les tables arrêtent les contours à cette longitude : la Tchouktchie et
    certaines îles des Fidji y sont en deux parties, avec une fausse frontière.
    """

    bornes = shapely.bounds(morceaux)
    ouest = (bornes[:, 0] <= -180 + LARGEUR_FENTES) & (bornes[:, 2] < 0)
    est = (bornes[:, 2] >= 180 - LARGEUR_FENTES) & (bornes[:, 0] > 0)
    a_reunir = np.intersect1d(lignes[ouest], lignes[est])
    if len(a_reunir) == 0:
        return morceaux, lignes

    pris = (ouest | est) & np.isin(lignes, a_reunir)
    reunis = []
    for ligne in a_reunir:
        a_droite = morceaux[est & (lignes == ligne)]
        a_gauche = morceaux[ouest & (lignes == ligne)]
        a_gauche = _decaler(a_gauche, np.full(len(a_gauche), 360.0))
        reunis.append(
            shapely.union_all(
                np.concatenate(
                    [a_droite, a_gauche, _combler_fentes(a_droite, a_gauche)]
                )
            )
        )
    reunis, lignes_reunies = _separer(np.array(reunis), a_reunir)

    return (
        np.concatenate([morceaux[~pris], reunis]),
        np.concatenate([lignes[~pris], lignes_reunies]),
    )


## 1.4 -- Allègement des contours ----------------------------------------------


def _alleger(morceaux, lignes, pixel: float):
    """
    Retire les détails bien plus petits qu'un pixel, mais garde toutes les îles.

    Une île trop petite pour être simplifiée devient un rectangle de la même
    taille. S'il y en a plusieurs dans un même pixel, une seule est gardée.
    """

    legers = shapely.simplify(morceaux, pixel * PRECISION, preserve_topology=False)
    minuscules = shapely.is_empty(legers)
    grands, lignes_grands = _separer(legers[~minuscules], lignes[~minuscules])

    bornes, lignes_iles = shapely.bounds(morceaux[minuscules]), lignes[minuscules]
    cases = np.floor((bornes[:, :2] + bornes[:, 2:]) / (2 * pixel))
    _, gardees = np.unique(
        np.column_stack([lignes_iles, cases]), axis=0, return_index=True
    )

    return (
        np.concatenate([grands, shapely.box(*bornes[gardees].T)]),
        np.concatenate([lignes_grands, lignes_iles[gardees]]),
    )


# 2 -- Projection d'une carte --------------------------------------------------


## 2.1 -- Systèmes de coordonnées ----------------------------------------------


def _crs_locale(centre: tuple[float, float]) -> str:
    """Projection de Lambert centrée sur un point : elle garde les surfaces."""

    return (
        f"+proj=laea +lon_0={centre[0]:.4f} +lat_0={centre[1]:.4f} +datum=WGS84"
        f" +to_meter={METRES_PAR_DEGRE} +no_defs"
    )


CRS_MONDE = (
    f"+proj=robin +lon_0={LONGITUDE_CENTRE_MONDE} +over +datum=WGS84"
    f" +to_meter={METRES_PAR_DEGRE} +no_defs"
)


def _transformer(crs: str) -> Transformer:
    """Passage des longitudes et latitudes à un système de coordonnées."""

    return Transformer.from_crs("EPSG:4326", crs, always_xy=True)


def _coins(formes) -> tuple:
    """Donne les longitudes, puis les latitudes, des quatre coins de chaque forme."""

    bornes = shapely.bounds(formes)
    return bornes[:, [0, 0, 2, 2]].ravel(), bornes[:, [1, 3, 1, 3]].ravel()


## 2.2 -- Centre d'une carte ---------------------------------------------------


def _vers_sphere(longitudes, latitudes):
    """Place des points sur une sphère de rayon 1."""

    lon, lat = np.radians(longitudes), np.radians(latitudes)
    return np.column_stack(
        [np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)]
    )


def _depuis_sphere(vecteur) -> tuple[float, float]:
    """Donne la longitude et la latitude dans la direction d'un vecteur."""

    x, y, z = vecteur
    return (
        float(np.degrees(np.arctan2(y, x))),
        float(np.degrees(np.arctan2(z, np.hypot(x, y)))),
    )


def calculer_centre(gdf) -> tuple[float, float]:
    """
    Calcule le centre d'une table : sa longitude, puis sa latitude.

    Il est à mi-chemin entre le centre des terres et le milieu de leur étendue.
    La moyenne se fait sur une sphère et non sur les longitudes : il n'y a donc
    pas de bord, et la position de la ligne de changement de date ne compte pas.
    """

    morceaux = shapely.get_parts(np.array(gdf.geometry))
    ouest, sud, est, nord = shapely.bounds(morceaux).T

    # Un territoire qui fait le tour de la Terre entoure un pôle
    if (est - ouest).max() > 300:
        return 0.0, 90.0 if sud.min() > 0 else -90.0

    milieux = shapely.get_coordinates(shapely.centroid(morceaux))
    surfaces = shapely.area(morceaux) * np.cos(np.radians(milieux[:, 1]))
    terres = _depuis_sphere(surfaces @ _vers_sphere(*milieux.T))

    # Milieu de l'étendue, vue depuis le centre des terres
    vue = _transformer(_crs_locale(terres))
    notables = surfaces >= ILOT_NEGLIGEABLE * surfaces.sum()
    x, y = vue.transform(*_coins(morceaux[notables]))
    etendue = vue.transform(
        (x.min() + x.max()) / 2, (y.min() + y.max()) / 2, direction="INVERSE"
    )

    return _depuis_sphere(_vers_sphere(*np.transpose([terres, etendue])).sum(axis=0))


## 2.3 -- Projection -----------------------------------------------------------


class Projection:
    """
    Façon de mettre à plat les territoires d'une carte.

    La carte d'un pays ou d'un continent est centrée sur ses propres terres
    (projection azimutale de Lambert, qui garde les surfaces) : aucun territoire
    n'est au bord, même de part et d'autre de la ligne de changement de date.
    La carte du monde suit la projection de Robinson, coupée là où il n'y a que
    de l'eau.
    """

    def __init__(self, gdf, monde: bool, pixels: int):
        """
        gdf : territoires de la carte.
        monde : indique s'il s'agit de la carte du monde.
        pixels : largeur de l'image, qui fixe le détail des contours.
        """

        self.monde = monde
        if monde:
            self.centre, self.crs = (LONGITUDE_CENTRE_MONDE, 0.0), CRS_MONDE
        else:
            self.centre = calculer_centre(gdf)
            self.crs = _crs_locale(self.centre)
        self._transformer = _transformer(self.crs)

        # Largeur approchée de la carte, à partir des coins de chaque morceau
        x, _ = self._transformer.transform(
            *_coins(shapely.get_parts(np.array(gdf.geometry)))
        )
        self.pixel = float(np.ptp(x[np.isfinite(x)])) / pixels

    def _projeter(self, formes):
        """Passe des longitudes et latitudes aux coordonnées de la carte."""

        return shapely.transform(
            formes,
            lambda points: np.column_stack(self._transformer.transform(*points.T)),
        )

    def _proches(self, morceaux, limites: tuple):
        """Indique les morceaux qui peuvent se trouver dans les limites données."""

        xmin, xmax, ymin, ymax = limites
        distance = np.radians(np.hypot(max(-xmin, xmax), max(-ymin, ymax)))
        rayon = np.degrees(2 * np.arcsin(min(1, distance / 2)))

        ouest, sud, est, nord = shapely.bounds(morceaux).T
        angles = np.degrees(
            np.arccos(
                np.clip(
                    _vers_sphere((ouest + est) / 2, (sud + nord) / 2)
                    @ _vers_sphere(*self.centre)[0],
                    -1,
                    1,
                )
            )
        )

        # À l'opposé du centre, un territoire s'étalerait tout autour de la carte
        lon, lat = (self.centre[0] + 360) % 360 - 180, -self.centre[1]
        oppose = (ouest <= lon) & (lon <= est) & (sud <= lat) & (lat <= nord)

        return (angles - np.hypot(est - ouest, nord - sud) / 2 <= rayon) & ~oppose

    def _couper_monde(self, morceaux, lignes, pays):
        """Range les morceaux de part et d'autre de la coupure de la carte du monde."""

        ouest, _, est, _ = shapely.bounds(morceaux).T
        entiers = np.array([PAYS_ENTIERS.get(nom, 0) for nom in pays])[lignes]
        decalage = np.where(est <= LONGITUDE_COUPURE, 360.0, 0.0)
        decalage[entiers == -1] = 0
        decalage[(entiers == 1) & (est < 0)] = 360
        decalage[(entiers == -1) & (ouest > 0)] = -360

        # Seul l'Antarctique est vraiment coupé
        coupes = (
            (ouest < LONGITUDE_COUPURE) & (LONGITUDE_COUPURE < est) & (entiers == 0)
        )
        bande = shapely.box(-180, -90, LONGITUDE_COUPURE, 90)
        reste = shapely.box(LONGITUDE_COUPURE, -90, 180, 90)
        recomposes = shapely.make_valid(morceaux[coupes])
        a_gauche = shapely.intersection(recomposes, bande)
        recomposes, lignes_coupees = _separer(
            shapely.union(
                shapely.intersection(recomposes, reste),
                _decaler(a_gauche, np.full(len(a_gauche), 360.0)),
            ),
            lignes[coupes],
        )

        return (
            np.concatenate([_decaler(morceaux, decalage)[~coupes], recomposes]),
            np.concatenate([lignes[~coupes], lignes_coupees]),
        )

    def appliquer(self, gdf, colonne_pays: str | None = None, limites=None):
        """
        Projette une table, et ne garde que ce qui sera visible.

        colonne_pays : colonne du nom des pays, utile à la carte du monde.
        limites : limites de la carte (xmin, xmax, ymin, ymax) ; None pour garder
        tous les territoires.
        """

        if gdf is None:
            return None

        morceaux, lignes = _separer(np.array(gdf.geometry), np.arange(len(gdf)))
        if limites is not None and not self.monde:
            proches = self._proches(morceaux, limites)
            morceaux, lignes = morceaux[proches], lignes[proches]

        morceaux, lignes = _recoller(morceaux, lignes)
        morceaux, lignes = _alleger(morceaux, lignes, self.pixel)
        if self.monde:
            pays = [""] * len(gdf) if colonne_pays is None else gdf[colonne_pays]
            morceaux, lignes = self._couper_monde(morceaux, lignes, pays)

        ouest, _, est, _ = shapely.bounds(morceaux).T
        morceaux = self._projeter(shapely.segmentize(morceaux, PAS_MAXIMAL))

        # Autour d'un pôle, les deux bords d'un territoire se rejoignent
        if abs(self.centre[1]) == 90:
            tour = est - ouest > 300
            morceaux[tour] = shapely.buffer(morceaux[tour], self.pixel * 0.01)
            morceaux, lignes = _separer(morceaux, lignes)

        if limites is not None:
            xmin, xmax, ymin, ymax = limites
            a, b, c, d = shapely.bounds(morceaux).T
            visibles = (a <= xmax) & (c >= xmin) & (b <= ymax) & (d >= ymin)
            morceaux, lignes = morceaux[visibles], lignes[visibles]

        # Reconstitution des lignes de la table
        ordre = np.argsort(lignes, kind="stable")
        gardees, rang = np.unique(lignes[ordre], return_inverse=True)
        return gpd.GeoDataFrame(
            gdf.iloc[gardees].drop(columns=gdf.geometry.name),
            geometry=shapely.multipolygons(morceaux[ordre], indices=rang),
            crs=self.crs,
        )


# 3 -- Cadrage de la carte -----------------------------------------------------


def cadrer(gdf, marge: float) -> tuple[float, float, float, float]:
    """
    Donne les limites d'une carte déjà projetée : (xmin, xmax, ymin, ymax).

    marge : part de la largeur et de la hauteur laissée autour des territoires.

    Un îlot minuscule et isolé ne vide pas la carte du reste, comme Clipperton
    pour l'Océanie : il ne compte que s'il est visité.
    """

    morceaux, lignes = shapely.get_parts(np.array(gdf.geometry), return_index=True)
    surfaces = shapely.area(morceaux)
    notables = surfaces >= ILOT_NEGLIGEABLE * surfaces.sum()
    notables |= gdf["visite"].to_numpy(dtype=bool)[lignes]

    xmin, ymin, xmax, ymax = shapely.total_bounds(morceaux[notables])
    marge_x, marge_y = marge * (xmax - xmin), marge * (ymax - ymin)
    return xmin - marge_x, xmax + marge_x, ymin - marge_y, ymax + marge_y
