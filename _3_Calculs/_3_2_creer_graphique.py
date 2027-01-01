################################################################################
# Projet de cartes de voyage                                                   #
# _3_Calculs/                                                                  #
# 3.2 – Fichier de création des graphiques cartes                              #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import colorsys
import json
import os
import random
import textwrap

import numpy as np
from matplotlib.figure import Figure
from matplotlib.patheffects import withStroke
from shapely.ops import polylabel

from _0_Utilitaires._0_15_dates import formater_temps_actuel
from _0_Utilitaires._0_2_fonctions_graphiques import (
    generer_couleur_aleatoire_hex,
    transformer_couleur_texte,
    rgb_to_hex,
)
from _0_Utilitaires._0_06_fonctions_utiles_traductions import traduire_pays
from _3_Calculs._3_3_envoyer_email import envoyer_email_avec_piece_jointe_smtp
from _3_Calculs._3_5_projection import Projection, cadrer
from _3_Calculs._3_6_coloriage import (
    COULEUR_DRAPEAU,
    DESSINS,
    DRAPEAUX,
    PALIERS_VISITES,
    TEINTE_DRAPEAU,
    VISITES,
    couleur_du_pays,
    couleurs_drapeau,
    dessiner_legende,
    palier_visites,
    placer_legende,
    remplir_territoires,
)

# Largeur de l'image, et hauteur à ne pas dépasser, en pouces
LARGEUR_IMAGE = 7.75
HAUTEUR_MAX_IMAGE = 15


# 1 -- Nom du fichier ----------------------------------------------------------


def creer_nom_fichier(chemin: str, nom: str, max_cartes: int | None):
    """Prépare le répertoire et renvoie un nom de fichier image disponible.

    Si ``max_cartes`` est défini, supprime le fichier image le plus ancien parmi
    les formats reconnus lorsque la limite est atteinte. En cas de collision,
    ajoute un numéro entre parenthèses avant l'extension.
    """

    # Crée la direction de sauvegarde du résultat si nécessaire
    if not os.path.exists(chemin):
        os.makedirs(chemin)

    # Suppression fichier le plus vieux si necessaire
    if max_cartes is not None:
        fichiers = [
            os.path.join(chemin, f)
            for f in os.listdir(chemin)
            if (
                os.path.isfile(os.path.join(chemin, f))
                and os.path.splitext(f)[1].lower()
                in [
                    ".eps",
                    ".jpg",
                    ".jpeg",
                    ".pdf",
                    ".pgf",
                    ".png",
                    ".ps",
                    ".raw",
                    ".rgba",
                    ".svg",
                    ".svgz",
                    ".tif",
                    ".tiff",
                    ".webp",
                ]
            )
        ]

        if len(fichiers) >= max(max_cartes, 1):
            os.remove(min(fichiers, key=os.path.getmtime))

    # Création d'un nom qui non utilisé
    nom = os.path.join(chemin, nom)
    nom_simple, type_fichier = os.path.splitext(nom)
    compteur = 2
    while os.path.exists(nom):
        nom = f"{nom_simple} ({compteur}){type_fichier}"
        compteur += 1

    return nom


# 2 -- Métadonnées -------------------------------------------------------------


def renvoyer_metadonnees(nom: str, **kwargs) -> dict | None:
    """Construit les métadonnées à associer à un fichier PNG ou PDF.

    Renvoie ``None`` pour les autres extensions : Matplotlib les refuse, et la carte
    ne serait pas créée. Les paramètres ``theme``, ``teintes``, ``qualite`` et
    ``granularite`` sont formatés spécifiquement ; les autres arguments sont ajoutés
    tels quels.
    """

    if os.path.splitext(nom)[1].strip(". ") not in ["png", "pdf"]:
        return None

    # Métadonnées par défaut
    metadonnees = {
        "Application": "MesVoyages",
        "Auteur": "Xavier Lacour",
        "Date": formater_temps_actuel(),
    }

    # Ajoute les métadonnées depuis kwargs
    if "theme" in kwargs:
        metadonnees["HSV"] = json.dumps(
            {
                "Bornes de luminosité et de saturation": kwargs["theme"],
                "Teintes possibles": kwargs.get("teintes"),
            }
        )

    if "qualite" in kwargs:
        metadonnees["Résolution de l'image"] = str(kwargs["qualite"])

    if "granularite" in kwargs:
        metadonnees["Granularité maximale"] = str(kwargs["granularite"])

    # Ajoute les autres kwargs (sauf ceux déjà traités)
    for key, value in kwargs.items():
        if key not in {"theme", "teintes", "qualite", "granularite"}:
            metadonnees[key] = value

    return metadonnees


# 3 -- Ajout des noms des territoires ------------------------------------------


## 3.1 -- Fonction de séparation des exclaves ----------------------------------


def point_isolement(geom):
    """Renvoie un point intérieur représentant une géométrie.

    Pour un multipolygone, seule la partie de plus grande surface est utilisée.
    """
    if geom.geom_type == "MultiPolygon":
        geom = max(geom.geoms, key=lambda g: g.area)

    return polylabel(geom)


## 3.2 -- Fonction d'ajout des noms des territoires ----------------------------


def ajouter_labels_carte(
    ax,
    gdf,
    colonne_label="subdivision",
    colonne_couleur="couleur",
    largeur_min=5,
    facteur_retour_ligne=3,
    espacement_lignes=0.8,
    facteur_taille=0.5,
    seuil_superficie: float = 0.3,
    langue: None | str = None,
    dict_trad_pays: dict = {},
    sur_image: bool = False,
):
    """
    Ajoute automatiquement des labels centrés sur une carte GeoPandas.

    Parameters
    ----------
    ax : matplotlib axis
        Axe matplotlib.

    gdf : GeoDataFrame
        GeoDataFrame contenant les géométries.

    colonne_label : str
        Colonne contenant les labels.

    colonne_couleur : str
        Colonne contenant les couleurs associées.

    largeur_min : int
        Largeur minimale des retours à la ligne.

    facteur_retour_ligne : float
        Facteur utilisé pour le wrapping du texte.

    espacement_lignes : float
        Espacement vertical des lignes.

    facteur_taille : float
        Facteur de taille du texte.

    sur_image : bool
        Écrit en blanc, avec un contour foncé, pour rester lisible sur un drapeau
        ou un dessin.

    """

    gdf = gdf.copy()

    # Dimensions des géométries
    bounds = gdf.geometry.bounds
    gdf["surface"] = gdf.geometry.area

    gdf["largeur"] = bounds["maxx"] - bounds["minx"]
    gdf["hauteur"] = bounds["maxy"] - bounds["miny"]

    # Taille du texte adaptative
    gdf["taille_texte"] = (
        (np.minimum(gdf["largeur"], gdf["hauteur"]) * facteur_taille)
        / np.sqrt(gdf[colonne_label].str.len())
    ).clip(lower=0.005, upper=2)

    # Centroïdes
    centroïdes = gdf.geometry.apply(point_isolement)

    for x, y, label, couleur, taille, largeur, surface in zip(
        centroïdes.x,
        centroïdes.y,
        gdf[colonne_label],
        gdf[colonne_couleur],
        gdf["taille_texte"],
        gdf["largeur"],
        gdf["surface"],
    ):

        if surface < seuil_superficie:
            continue

        label_retour_ligne = "\n".join(
            textwrap.wrap(
                traduire_pays(pays=label, langue=langue, referentiel=dict_trad_pays),
                width=max(largeur_min, int(largeur * facteur_retour_ligne)),
                break_long_words=False,
            )
        )

        ax.text(
            x,
            y,
            label_retour_ligne,
            fontsize=taille,
            fontfamily=["Lucida Handwriting", "Arial", "sans-serif"],
            ha="center",
            va="center",
            color="#FFFFFF" if sur_image else transformer_couleur_texte(couleur),
            path_effects=(
                [withStroke(linewidth=taille * 0.3, foreground="#1F2433")]
                if sur_image
                else None
            ),
            linespacing=espacement_lignes,
            zorder=5,
        )


# 4 -- Fonction d'ajout des couleurs -------------------------------------------


## 4.1 -- Attribution de la couleur à une ligne donnée -------------------------


def attribuer_couleur_une_ligne(
    ligne,
    coloriage: str | None,
    theme: dict,
    teintes: list | None,
    couleur_non_visites: str,
    chemin: str,
):
    """Détermine la couleur d'une ligne selon sa visite et le coloriage choisi.

    Les territoires non visités utilisent ``couleur_non_visites``. Sans drapeau, un
    territoire visité prend une couleur tirée au hasard parmi les teintes.
    """

    # Territoire non visité
    if not ligne["visite"]:
        return couleur_non_visites

    if coloriage == VISITES:
        return PALIERS_VISITES[palier_visites(ligne["visites"])]

    if coloriage in (DRAPEAUX, DESSINS):
        couleur = couleur_du_pays(coloriage, ligne["Pays"], chemin)
        if couleur is not None:
            return couleur

    if coloriage in (COULEUR_DRAPEAU, TEINTE_DRAPEAU):
        couleurs, vives = couleurs_drapeau(chemin, ligne["Pays"])

        # Couleur exacte du drapeau
        if coloriage == COULEUR_DRAPEAU and couleurs:
            return rgb_to_hex(random.choice(couleurs))

        # Couleur de la même teinte
        if coloriage == TEINTE_DRAPEAU and (vives or couleurs):
            r, g, b = random.choice(vives or couleurs)
            teintes = [colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)[0]]

    return generer_couleur_aleatoire_hex(preset=theme, teintes_autorisees=teintes)


## 4.2 -- Fonction d'application à toute la table ------------------------------


def ajouter_couleurs(
    gdf,
    theme: dict,
    teintes: list | None,
    couleur_non_visites: str,
    couleur_de_fond: str,
    coloriage: str | None,
    chemin: str,
):
    """Ajoute la colonne ``couleur`` à chaque ligne du GeoDataFrame.

    La couleur de la Caspian Sea est ensuite remplacée par ``couleur_de_fond``.
    Renvoie le GeoDataFrame modifié.
    """

    # On ajoute la couleur de chaque ligne
    gdf["couleur"] = gdf.apply(
        lambda x: (
            attribuer_couleur_une_ligne(
                ligne=x,
                coloriage=coloriage,
                theme=theme,
                teintes=teintes,
                couleur_non_visites=couleur_non_visites,
                chemin=chemin,
            )
        ),
        axis=1,
    )

    # Gestion de la mer Caspienne
    gdf.loc[gdf["Pays"] == "Caspian Sea", "couleur"] = couleur_de_fond

    # Renvoi
    return gdf


# 5 -- Fonction de création de la carte ----------------------------------------


def creer_image_carte(
    gdf,
    gdf_monde=None,
    gdf_regions=None,
    gdf_eau=None,
    theme: dict = {
        "min_luminosite": 0.8,
        "max_luminosite": 0.95,
        "min_saturation": 0.2,
        "max_saturation": 0.4,
    },
    teintes_autorisees: None | list = None,
    couleur_non_visites: str = "#ECEBED",
    couleur_pays_contours: str = "#F7F7F7",
    couleur_de_fond: str = "#FFFFFF",
    couleur_lacs: str = "#CEE3F5",
    chemin_impression: str = "",
    nom: str = "Carte.jpg",
    qualite: int = 400,
    blabla=True,
    limite_n_cartes: int | None = 10,
    afficher_nom_lieu: bool = True,
    marge_carte=0.03,
    monde: bool = False,
    adresse_email: str | None = None,
    langue: None | str = None,
    dict_trad_pays: dict = {},
    chemin_drapeaux: str = "",
    coloriage: str | None = None,
    titre_legende: str = "",
):
    r"""
    Crée une image de carte à partir d'un GeoDataFrame et l'exporte dans un fichier d'image.

    Cette fonction génère une carte basée sur un GeoDataFrame donné, applique une couleur spécifique à chaque ligne
    (en fonction de la colonne "visite"), puis exporte l'image dans un fichier au format spécifié par le nom de fichier.

    Paramètres :
    – gdf (GeoDataFrame) : Le GeoDataFrame contenant la carte à créer.
    – gdf_monde (GeoDataFrame, optionnel) : Le GeoDataFrame contenant les frontières nationales. Par défaut, `None`.
    – gdf_regions (GeoDataFrame, optionnel) : Le GeoDataFrame contenant les frontières régionales. Par défaut, `None`.
    – gdf_eau (GeoDataFrame, optionnel) : Le GeoDataFrame contenant les surfaces d'eau. Par défaut, `None`.
    – theme (dict, optionnel) : Un dictionnaire définissant les paramètres de luminosité et de saturation pour le thème de la carte. Par défaut, il contient des valeurs prédéfinies pour la luminosité et la saturation.
    – teintes_autorisees (list, optionnel) : Une liste de teintes spécifiques (valeurs comprises entre 0.0 et 1.0) qui limitent les couleurs générées à certains types (par exemple, pour cibler certaines nuances). Par défaut, `None`, ce qui signifie que toutes les teintes peuvent être utilisées.
    – couleur_non_visites (str) : La couleur à utiliser pour les éléments où la variable "visite" est False (par exemple, couleur grise pour les éléments non visités). Par défaut, `"#ecebed"`.
    – couleur_de_fond (str) : La couleur de fond de la carte. Par défaut, `"#FFFFFF"`.
    – couleur_lacs (str) : La couleur utilisée pour les lacs et autres plans d'eau. Par défaut, `"#cee3f5"`.
    – chemin_impression (str) : Le chemin où le fichier d'image sera sauvegardé. Par défaut, le répertoire du fichier courant.
    – nom (str) : Le nom du fichier image exporté. Par défaut, "Carte.jpg".
    – qualite (int) : La qualité de l'image exportée, exprimée en DPI (points par pouce). Par défaut, 400 DPI.
    – blabla (bool, optionnel) : Un paramètre booléen permettant l'affichage du suivi d'éxecution de la fonction. Par défaut, `True`.
    – limite_n_cartes (int, optionnel) : Le nombre maximum de cartes additionnelles à générer. Par défaut, `10`.
    – monde (bool) : Indique s'il s'agit de la carte du monde, qui a sa propre projection. Par défaut, `False`.
    – coloriage (str, optionnel) : Ce qui colorie les lieux visités à la place des teintes : drapeaux, dessins, nombre de visites... Par défaut, `None`.
    – titre_legende (str) : Le titre de la légende du nombre de visites.

    Retourne :
    – L'exception rencontrée si l'envoi par e-mail a échoué, sinon None. L'image est enregistrée à l'emplacement spécifié dans chemin_impression.
    """

    # Pays présents
    liste_pays = list(gdf["Pays"].unique())

    # Ajout des couleurs
    gdf = ajouter_couleurs(
        gdf=gdf,
        theme=theme,
        teintes=teintes_autorisees,
        couleur_non_visites=couleur_non_visites,
        couleur_de_fond=couleur_de_fond,
        coloriage=coloriage,
        chemin=chemin_drapeaux,
    )

    # Centrage de la carte sur ses territoires, et coordonnées correspondantes
    dpi = max(min(qualite, 4500), 100)
    projection = Projection(gdf=gdf, monde=monde, pixels=LARGEUR_IMAGE * dpi)
    gdf = projection.appliquer(gdf=gdf, colonne_pays="Pays")
    limites = cadrer(gdf=gdf, marge=marge_carte)
    gdf_monde, gdf_regions, gdf_eau = (
        projection.appliquer(gdf=table, colonne_pays=colonne, limites=limites)
        for table, colonne in (
            (gdf_monde, "name_0"),
            (gdf_regions, "name_0"),
            (gdf_eau, None),
        )
    )

    # Crée le graphique
    if blabla:
        print("Création du graphique.", end=" ")

    # Sélection du périmètre – Ajout des pays aux alentours
    xmin, xmax, ymin, ymax = limites
    proportion = (ymax - ymin) / (xmax - xmin)
    largeur = min(LARGEUR_IMAGE, HAUTEUR_MAX_IMAGE / proportion)
    pixel = (xmax - xmin) / (largeur * dpi)
    # Sans pyplot : une carte n'a pas besoin d'une fenêtre, même cachée
    fig = Figure(figsize=(largeur, largeur * proportion))
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set_axis_off()
    fig.patch.set_facecolor(couleur_de_fond)

    # Ajout de la carte principale
    gdf.plot(
        ax=ax,
        color=gdf["couleur"],
        edgecolor="black",
        linewidth=0.008,
        zorder=1,
        aspect=None,
    )

    # Drapeaux et dessins ; un trait sépare deux territoires du même pays
    sur_image = coloriage in (DRAPEAUX, DESSINS)
    if sur_image:
        visites = gdf[gdf["visite"].astype(bool)]
        remplir_territoires(
            ax=ax,
            gdf=visites,
            coloriage=coloriage,
            chemin_drapeaux=chemin_drapeaux,
            pixel=pixel,
        )
        visites.plot(
            ax=ax,
            color="none",
            edgecolor="#2B3350",
            linewidth=0.25,
            zorder=1.6,
            aspect=None,
        )

    if gdf_monde is not None:

        # Ajout des frontières de façon plus marquée
        if blabla:
            print("Ajout des frontières nationales", end="")

        gdf_monde.plot(
            ax=ax,
            color=gdf_monde["name_0"].apply(
                lambda x: (
                    couleur_de_fond
                    if x == "Caspian Sea"
                    else ("none" if x in liste_pays else couleur_pays_contours)
                )
            ),
            edgecolor=gdf_monde["name_0"].apply(
                lambda x: "black" if x in liste_pays else "dimgrey"
            ),
            linewidth=0.04,
            zorder=3,
            aspect=None,
        )

    if gdf_regions is not None:

        gdf_regions = gdf_regions[
            gdf_regions["name_0"].isin(
                list(gdf.loc[(gdf["Granu"] >= 1), "Pays"].unique())
            )
        ]

        if len(gdf_regions) > 0:

            if blabla:
                print(", des régions", end="")

            gdf_regions.plot(
                ax=ax,
                color="none",
                edgecolor="black",
                linewidth=0.017,
                zorder=2,
                aspect=None,
            )

    if gdf_eau is not None:

        if blabla:
            print(", des lacs", end="")

        if len(gdf_eau) > 0:
            gdf_eau.plot(
                ax=ax,
                color=couleur_lacs,
                edgecolor="none",
                alpha=1,
                zorder=4,
                aspect=None,
            )

    # Affichage du nom de la région
    if afficher_nom_lieu:
        ajouter_labels_carte(
            ax=ax,
            gdf=gdf,
            colonne_label="subdivision",
            colonne_couleur="couleur",
            largeur_min=5,
            facteur_retour_ligne=3,
            espacement_lignes=0.8,
            facteur_taille=0.5,
            langue=langue,
            dict_trad_pays=dict_trad_pays,
            sur_image=sur_image,
        )

    # Légende du nombre de visites
    if coloriage == VISITES:
        placer_legende(
            ax=ax,
            image=dessiner_legende(
                titre=titre_legende,
                maximum=int(gdf["visites"].max()),
                largeur=max(300, min(3000, round(0.2 * largeur * dpi))),
            ),
            limites=limites,
            gdf=gdf,
            gdf_monde=gdf_monde,
        )

    # Les images ajoutées ont pu changer les limites
    ax.set_xlim(xmin, xmax)
    ax.set_ylim(ymin, ymax)

    # Enregistrer la carte dans un fichier sans l'afficher
    if blabla:
        print(". Sauvegarde de l'image.", end=" ")

    nom_fig = creer_nom_fichier(
        chemin=chemin_impression, nom=nom, max_cartes=limite_n_cartes
    )
    fig.savefig(
        nom_fig,
        dpi=dpi,
        metadata=renvoyer_metadonnees(
            nom=nom,
            theme=theme,
            teintes=teintes_autorisees,
            qualite=qualite,
            granularite=max(gdf["Granu"]),
        ),
    )

    erreur_email = None
    if adresse_email is not None:

        if blabla:
            print("Envoi par e-mail.")

        resultat = envoyer_email_avec_piece_jointe_smtp(
            email_destinataire=adresse_email,
            sujet=os.path.splitext(nom)[0],
            contenu="",
            chemin_fichier=chemin_impression,
            nom_fichier_destinataire=os.path.basename(nom_fig),
        )
        if resultat is not True:
            erreur_email = resultat

    if blabla == True:
        print("Terminé.")

    return erreur_email
