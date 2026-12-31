################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.000 – Récupération et dessin de l'icône d'un pays                        #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import importlib
import pkgutil
import re
import unicodedata

from functools import lru_cache
from hashlib import sha256
from random import Random

from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPainter, QColor, QPainterPath, QPen, QImage

from _0_Utilitaires._0_23_journal import journal
from _4_Interface import _4_4_Icones_pays

# Dossier contenant les icônes
PACKAGE_ICONES = _4_4_Icones_pays

# Couleurs de la toile, réutilisables par les autres scripts.
OR = QColor("#C9A24B")
BORD = OR
PAPIER_HAUT = QColor("#FFFEFA")
FOND_TOILE = QColor("#FBF8F0")

# Grille de masquage : 100 x 100 = 10 000 cases (0,01 point de pourcentage par case).
TAILLE_GRILLE_MASQUAGE = 100
NOMBRE_CASES_MASQUAGE = TAILLE_GRILLE_MASQUAGE**2


# 1 -- Fonctions utiles --------------------------------------------------------


def normaliser_nom_pays(nom: str) -> str:
    """Normalise un nom de pays (accents compris) pour retrouver son module."""
    nom_temp = unicodedata.normalize("NFKD", nom)
    nom_temp = "".join(c for c in nom_temp if not unicodedata.combining(c))
    nom_temp = nom_temp.lower().strip()
    nom_temp = re.sub(r"[^a-z0-9]+", "_", nom_temp)
    nom_temp = re.sub(r"_+", "_", nom_temp)
    nom_temp = nom_temp.strip("_")
    return nom_temp


# 2 -- Récupération de la fonction ---------------------------------------------


@lru_cache(maxsize=None)
def charger_icone_pays(nom_pays: str):
    """
    Charge dynamiquement la fonction de dessin associée à un pays.

    Retourne None si aucune icône n'est disponible.
    """

    nom_temp = normaliser_nom_pays(nom_pays)

    # Recherche du module correspondant
    for module_info in pkgutil.iter_modules(PACKAGE_ICONES.__path__):

        correspondance = re.fullmatch(
            r"_4_4_\d+_(.+)",
            module_info.name,
        )

        if correspondance is None:
            continue

        nom_module = correspondance.group(1)

        if nom_module != nom_temp:
            continue

        # Import dynamique du module
        module = importlib.import_module(
            f"{PACKAGE_ICONES.__name__}.{module_info.name}"
        )

        # Récupération de la fonction de dessin
        fonction = getattr(
            module,
            f"draw_{nom_temp}_icon",
            None,
        )

        return fonction

    return None


# 3 -- Masquage de la partie non visitée ---------------------------------------


@lru_cache(maxsize=128)
def _creer_icone_partielle(
    fonction_icone,
    taille_px: int,
    nombre_cases_visibles: int,
    seed_pays: str,
):
    """Rasterise l'icône puis masque les cases non visitées d'une grille 50 x 50.

    La permutation des cases est déterministe : le nom du pays sert de graine.
    À mesure que pct augmente, les cases déjà révélées restent visibles.
    Les cases masquées deviennent totalement transparentes et laissent donc
    apparaître le fond ivoire de la toile.

    L'image renvoyée est mise en cache : elle ne doit pas être modifiée.
    """
    image = QImage(
        taille_px,
        taille_px,
        QImage.Format.Format_ARGB32,
    )
    image.fill(Qt.GlobalColor.transparent)

    rendu = QPainter(image)
    rendu.setRenderHints(
        QPainter.RenderHint.Antialiasing | QPainter.RenderHint.SmoothPixmapTransform
    )
    # Reprend les attributs de départ du painter de la toile : certaines
    # fonctions d'icône peuvent s'appuyer sur le pinceau ou le fond courant.
    rendu.setPen(QPen(BORD, max(0.6, taille_px * 0.005)))
    rendu.setBrush(FOND_TOILE)
    try:
        fonction_icone(
            rendu,
            QPointF(taille_px / 2.0, taille_px / 2.0),
            taille_px * 0.98,
        )
    finally:
        rendu.end()

    nombre_cases_visibles = max(
        0, min(int(nombre_cases_visibles), NOMBRE_CASES_MASQUAGE)
    )
    if nombre_cases_visibles >= NOMBRE_CASES_MASQUAGE:
        return image

    # Python hash() varie d'un lancement à l'autre : SHA-256 garantit une
    # graine stable entre les sessions pour un même nom de pays.
    graine = int.from_bytes(
        sha256(str(seed_pays).strip().casefold().encode("utf-8")).digest()[:8],
        byteorder="big",
    )
    ordre_cases = list(range(NOMBRE_CASES_MASQUAGE))
    Random(graine).shuffle(ordre_cases)
    cases_visibles = set(ordre_cases[:nombre_cases_visibles])

    # Efface les cases non visitées avec CompositionMode_Clear : contrairement
    # à un voile, le dessin disparaît réellement et le papier reste visible.
    effaceur = QPainter(image)
    effaceur.setCompositionMode(QPainter.CompositionMode.CompositionMode_Clear)
    effaceur.setRenderHint(QPainter.RenderHint.Antialiasing, False)

    for indice_case in range(NOMBRE_CASES_MASQUAGE):
        if indice_case in cases_visibles:
            continue

        ligne, colonne = divmod(indice_case, TAILLE_GRILLE_MASQUAGE)
        x0 = colonne * taille_px // TAILLE_GRILLE_MASQUAGE
        x1 = (colonne + 1) * taille_px // TAILLE_GRILLE_MASQUAGE
        y0 = ligne * taille_px // TAILLE_GRILLE_MASQUAGE
        y1 = (ligne + 1) * taille_px // TAILLE_GRILLE_MASQUAGE
        effaceur.fillRect(
            QRectF(x0, y0, x1 - x0, y1 - y0),
            QColor(0, 0, 0, 0),
        )

    effaceur.end()
    return image


# 4 -- Dessin de l'icône (fonctions à réutiliser) ------------------------------


def dessiner_icone_pays(
    painter,
    zone,
    fonction_icone,
    pct_visible=None,
    seed_masquage="",
):
    """Dessine l'icône centrée dans zone (QRectF), sans cadre.

    pct_visible : None ou 1.0 pour le dessin complet, sinon la proportion
    visible entre 0.0 et 1.0.
    seed_masquage : en général le nom du pays ; fixe la mosaïque.
    """
    if fonction_icone is None:
        return

    cote = min(zone.width(), zone.height())

    painter.save()
    try:
        chemin = QPainterPath()
        chemin.addRect(zone)
        # IntersectClip conserve un éventuel découpage déjà posé par l'appelant.
        painter.setClipPath(chemin, Qt.ClipOperation.IntersectClip)

        if pct_visible is None or float(pct_visible) >= 1.0:
            # Mode classique : dessin vectoriel direct, sans rasterisation.
            fonction_icone(painter, zone.center(), cote * 0.98)
        else:
            # Une image mise en cache évite de recalculer le masque à chaque frame
            # d'une animation.
            taille_px = max(1, round(cote))
            nombre_cases_visibles = round(
                max(0.0, min(float(pct_visible), 1.0)) * NOMBRE_CASES_MASQUAGE
            )
            image = _creer_icone_partielle(
                fonction_icone,
                taille_px,
                nombre_cases_visibles,
                str(seed_masquage),
            )
            # Zone carrée centrée : l'image n'est pas déformée.
            carre = QRectF(0, 0, cote, cote)
            carre.moveCenter(zone.center())
            painter.drawImage(carre, image)
    except Exception:
        journal.exception("Icône de pays impossible à dessiner")
    finally:
        painter.restore()


def dessiner_toile(
    painter,
    rect,
    fonction_icone,
    pct_visible=None,
    seed_masquage="",
):
    """Cadre doré carré + illustration, coupée aux bords de la toile.

    pct_visible permet de rendre transparente la partie non visitée du dessin.
    """
    cote = rect.width()
    painter.setPen(QPen(BORD, max(1.0, cote * 0.012)))
    painter.setBrush(PAPIER_HAUT)
    painter.drawRoundedRect(rect, cote * 0.03, cote * 0.03)

    toile = rect.adjusted(cote * 0.04, cote * 0.04, -cote * 0.04, -cote * 0.04)
    painter.setPen(QPen(BORD, max(0.6, cote * 0.005)))
    painter.setBrush(FOND_TOILE)
    painter.drawRect(toile)

    dessiner_icone_pays(
        painter,
        toile,
        fonction_icone,
        pct_visible=pct_visible,
        seed_masquage=seed_masquage,
    )
