################################################################################
# Projet de cartes de voyage                                                   #
# _0_Utilitaires                                                               #
# 0.2 – Couleurs, dégradés et lisibilité                                       #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import colorsys
import math
import random

from PyQt6.QtCore import QPointF, QRectF
from PyQt6.QtGui import QColor, QLinearGradient

# Couleur de chaque continent dans toute l'interface, d'ouest en est
COULEURS_CONTINENTS = {
    "North America": "#2F60C4",
    "South America": "#2E8B57",
    "Europe": "#7D4BAA",
    "Africa": "#CC841C",
    "Asia": "#BF433B",
    "Oceania": "#0F838C",
    "Antarctica": "#6E8299",
}

# Encre des textes et des contours posés sur une couleur vive
ENCRE = "#1B2038"


# 1 -- Nuances d'une couleur ---------------------------------------------------


def melanger(couleur_1: QColor | str, couleur_2: QColor | str, part: float) -> QColor:
    """Mélange deux couleurs : 0 renvoie la première, 1 la seconde."""

    part = max(0.0, min(1.0, part))
    return QColor(
        *(
            round(a + (b - a) * part)
            for a, b in zip(
                QColor(couleur_1).getRgb(), QColor(couleur_2).getRgb(), strict=True
            )
        )
    )


def eclaircir(couleur: QColor | str, part: float = 0.20) -> QColor:
    """Rapproche une couleur du blanc."""

    return melanger(couleur, "#FFFFFF", part)


def assombrir(couleur: QColor | str, part: float = 0.20) -> QColor:
    """Rapproche une couleur du noir."""

    return melanger(couleur, "#000000", part)


def avec_alpha(couleur: QColor | str, alpha: int) -> QColor:
    """Copie une couleur avec l'opacité demandée, de 0 à 255."""

    couleur = QColor(couleur)
    couleur.setAlpha(max(0, min(255, alpha)))
    return couleur


# 2 -- Dégradés ----------------------------------------------------------------


def degrade(debut: QPointF | tuple, fin: QPointF | tuple, *etapes) -> QLinearGradient:
    """
    Dégradé entre deux points.

    etapes : couleurs, réparties régulièrement, ou couples (position, couleur).
    """

    debut, fin = (p if isinstance(p, QPointF) else QPointF(*p) for p in (debut, fin))
    resultat = QLinearGradient(debut, fin)
    pas = max(1, len(etapes) - 1)
    for i, etape in enumerate(etapes):
        position, couleur = etape if isinstance(etape, tuple) else (i / pas, etape)
        resultat.setColorAt(position, QColor(couleur))
    return resultat


def degrade_vertical(zone: QRectF, *etapes) -> QLinearGradient:
    """Dégradé du haut vers le bas d'une zone."""

    return degrade(zone.topLeft(), zone.bottomLeft(), *etapes)


def degrade_horizontal(zone: QRectF, *etapes) -> QLinearGradient:
    """Dégradé de la gauche vers la droite d'une zone."""

    return degrade(zone.topLeft(), zone.topRight(), *etapes)


def degrade_haut_bas(haut: float, bas: float, *etapes) -> QLinearGradient:
    """Dégradé vertical entre deux ordonnées."""

    return degrade(QPointF(0, haut), QPointF(0, bas), *etapes)


def degrade_gauche_droite(gauche: float, droite: float, *etapes) -> QLinearGradient:
    """Dégradé horizontal entre deux abscisses."""

    return degrade(QPointF(gauche, 0), QPointF(droite, 0), *etapes)


# 3 -- Mélange de plusieurs couleurs -------------------------------------------


def interpoler_couleurs(
    couleurs,
    poids=None,
    retour="qcolor",
    espace="hsv",
):
    """
    Interpole plusieurs couleurs.

    Paramètres
    ----------
    couleurs : list | tuple | dict
        Couleurs à interpoler. Les valeurs peuvent être des QColor ou des
        chaînes hexadécimales.

    poids : list | tuple | dict | None
        Poids associés aux couleurs. Si None, toutes les couleurs ont le
        même poids. Les poids sont normalisés automatiquement.

    retour : {"qcolor", "hexa", "hsv"}
        Format de sortie :
        - "qcolor" : renvoie un QColor ;
        - "hexa"   : renvoie une chaîne hexadécimale ;
        - "hsv"    : renvoie un tuple (h, s, v).

        Pour "hsv", h, s et v sont dans [0, 1].

    espace : {"hsv", "rvb"}
        Espace dans lequel se fait le mélange :
        - "hsv" : garde des couleurs vives, pour des teintes proches ;
        - "rvb" : passe par des tons neutres, pour des teintes éloignées. En
          "hsv", un mélange d'orange et de bleu deviendrait vert ou mauve.

    Retour
    ------
    QColor | str | tuple
        Couleur interpolée dans le format demandé.
    """

    # Préparation des couleurs
    if isinstance(couleurs, dict):
        couleurs = list(couleurs.values())

    couleurs = list(couleurs)

    if not couleurs:
        couleurs = ["#FFFFFF"]

    couleurs = [
        couleur if isinstance(couleur, QColor) else QColor(couleur)
        for couleur in couleurs
    ]

    if any(not couleur.isValid() for couleur in couleurs):
        raise ValueError("Une ou plusieurs couleurs sont invalides.")

    # Préparation des poids
    if poids is None:
        poids = [1.0] * len(couleurs)

    elif isinstance(poids, dict):
        poids = list(poids.values())

    else:
        poids = list(poids)

    somme_poids = sum(poids)

    if (
        len(poids) != len(couleurs)
        or any(poids_i < 0 for poids_i in poids)
        or somme_poids <= 0
    ):
        return interpoler_couleurs(
            couleurs=couleurs, poids=None, retour=retour, espace=espace
        )

    poids = [poids_i / somme_poids for poids_i in poids]

    # Mélange en RVB : la moyenne est ensuite traitée comme une seule couleur
    if espace == "rvb":
        composantes = [couleur.getRgbF()[:3] for couleur in couleurs]
        couleurs = [
            QColor.fromRgbF(
                *(
                    min(1.0, sum(c * p for c, p in zip(canal, poids, strict=True)))
                    for canal in zip(*composantes, strict=True)
                )
            )
        ]
        poids = [1.0]

    # Conversion HSV
    hsv = []

    for couleur in couleurs:
        h, s, v, _ = couleur.getHsvF()

        # QColor renvoie -1 pour la teinte des couleurs achromatiques
        # (gris, blanc, noir...). On lui attribue ici une teinte neutre
        # pour éviter de faire tourner artificiellement la couleur.
        if h < 0:
            h = 0.0

        hsv.append((h, s, v))

    # Interpolation de la teinte
    # On calcule la moyenne circulaire des teintes sur le cercle HSV.
    # Cela évite par exemple que 350° + 10° donnent artificiellement 180°.

    x = 0.0
    y = 0.0

    for (h, _, _), poids_i in zip(hsv, poids):
        angle = h * math.tau
        x += math.cos(angle) * poids_i
        y += math.sin(angle) * poids_i

    if abs(x) < 1e-12 and abs(y) < 1e-12:
        h = 0.0
    else:
        h = (math.atan2(y, x) / math.tau) % 1.0

    # Interpolation linéaire de saturation et luminosité
    s = sum(s_i * poids_i for (_, s_i, _), poids_i in zip(hsv, poids))

    v = sum(v_i * poids_i for (_, _, v_i), poids_i in zip(hsv, poids))

    hsv_resultat = (h, s, v)

    # Format de sortie
    if retour == "hsv":
        return hsv_resultat

    resultat = QColor()
    resultat.setHsvF(h, s, v)

    if retour == "qcolor":
        return resultat

    if retour == "hexa":
        return resultat.name()

    return "#FFFFFF"


# 4 -- Couleurs tirées au sort -------------------------------------------------


def generer_couleur_aleatoire_hex(
    preset: dict = {},
    teintes_autorisees: list | None = None,
):
    """
    Génère une couleur aléatoire au format hexadécimal avec des restrictions basées sur un preset.

    Args:
    – preset (dict) : Un dictionnaire contenant les luminosités et saturations minimales et maximales autorisées (entre 0 et 1).
    – teintes_autorisees (list): Liste de teintes spécifiques (de 0.0 à 1.0) pour restreindre la génération de couleurs. Défaut : None (toutes les teintes sont autorisées).

    Returns:
    – couleur_hex (str): Couleur au format hexadécimal.
    """
    # Récupération du préset
    config = {
        param: max(0, min(preset.get(param, 0.5), 1))
        for param in [
            "min_luminosite",
            "max_luminosite",
            "min_saturation",
            "max_saturation",
        ]
    }

    # Conversion HSV –> RGB
    r, g, b = colorsys.hsv_to_rgb(
        (
            random.choice(teintes_autorisees) if teintes_autorisees else random.random()
        ),  # Teinte
        random.uniform(
            config["min_saturation"], config["max_saturation"]
        ),  # Saturation
        random.uniform(
            config["min_luminosite"], config["max_luminosite"]
        ),  # Luminosité
    )

    # Conversion RGB –> Hex
    return "#{:02x}{:02x}{:02x}".format(int(r * 255), int(g * 255), int(b * 255))


def renvoyer_couleur_widget(style, teinte, nuances, clair, sombre):
    """Sélectionne une couleur de widget selon le style.

    Le style 0 génère une couleur aléatoire, le style 1 utilise `clair`
    et les autres styles utilisent `sombre`.
    """
    if style == 0:
        return generer_couleur_aleatoire_hex(preset=nuances, teintes_autorisees=teinte)
    elif style == 1:
        return clair
    else:
        return sombre


# 5 -- Lisibilité d'un texte ---------------------------------------------------


def transformer_couleur_texte(bg_color):
    """
    Détermine la couleur de texte optimale (noir ou blanc) en fonction de la couleur de fond donnée en hexadécimal.

    Cette fonction convertit une couleur de fond donnée en format hexadécimal en ses composantes RGB,
    calcule la luminosité de cette couleur selon la formule standard WCAG, puis décide de la couleur
    de texte à utiliser pour assurer une bonne lisibilité. Si la luminosité est faible, le texte sera blanc,
    sinon il sera noir.

    Paramètres :
    – bg_color (str) : La couleur de fond en format hexadécimal (par exemple, "#RRGGBB").

    Retourne :
    – str : La couleur de texte recommandée en format hexadécimal, soit "#E5E9F0" pour blanc, soit "#2C2C2C" pour noir.
    """

    # Convertir une couleur hexadécimale en RGB
    r, g, b = [int(bg_color[i : i + 2], 16) for i in (1, 3, 5)]

    # Si la luminosité est faible, mettre du texte blanc, sinon du texte noir
    return "#E5E9F0" if 0.299 * r + 0.587 * g + 0.114 * b < 128 else "#2C2C2C"


def renvoyer_couleur_texte(style, couleur):
    """Choisit la couleur de texte selon le style et la couleur de fond.

    Le style 0 analyse la couleur fournie ; les autres styles utilisent
    respectivement un fond blanc ou noir.
    """
    if style == 0:
        return transformer_couleur_texte(couleur)
    elif style == 1:
        return transformer_couleur_texte("#FFFFFF")
    else:
        return transformer_couleur_texte("#000000")


def contraste(couleur_1: QColor, couleur_2: QColor) -> float:
    """Mesure le contraste de deux couleurs, de 1 (identiques) à 21 (noir et blanc)."""

    clartes = []
    for couleur in (couleur_1, couleur_2):
        r, v, b = (
            x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4
            for x in (couleur.redF(), couleur.greenF(), couleur.blueF())
        )
        clartes.append(0.2126 * r + 0.7152 * v + 0.0722 * b + 0.05)

    return max(clartes) / min(clartes)


def texte_sur_vive(couleur: QColor) -> QColor:
    """Donne du blanc tant qu'il se lit bien sur la couleur, sinon l'encre."""

    blanc = QColor("#FFFFFF")
    return blanc if contraste(blanc, couleur) >= 3.5 else QColor(ENCRE)


# 6 -- Conversion --------------------------------------------------------------


def rgb_to_hex(rgb):
    """Convertit un triplet de composantes RGB en couleur hexadécimale."""
    return "#{:02x}{:02x}{:02x}".format(*rgb)
