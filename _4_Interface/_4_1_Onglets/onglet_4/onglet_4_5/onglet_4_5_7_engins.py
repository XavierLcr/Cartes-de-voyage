################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_5                                #
# Onglet 4.5.7 – Ballons, cerfs-volants et montgolfières des voyages           #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import math
import random
from dataclasses import dataclass

from PyQt6.QtCore import QPointF, QRectF, QSizeF, Qt
from PyQt6.QtGui import QColor, QPainter, QPainterPath, QPixmap, QRadialGradient

from _0_Utilitaires._0_02_couleurs import avec_alpha, melanger
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_5.onglet_4_5_1_calculs import (
    BALLON,
    CERF_VOLANT,
    MONTGOLFIERE,
    Voyage,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_5.onglet_4_5_2_cadre import Images
from _4_Interface._4_3_Dessins._4_3_0_outils import crayon
from _4_Interface._4_3_Dessins._4_3_4_Transports import _4_3_4_8_cerf_volant as cv
from _4_Interface._4_3_Dessins._4_3_4_Transports import _4_3_4_9_ballon as bl
from _4_Interface._4_3_Dessins._4_3_4_Transports._4_3_4_6_montgolfiere import (
    Montgolfiere,
)

# Seconde couleur d'un engin, qui le distingue de ses voisins du même continent
COMPAGNONS = ("#F6CB5A", "#F59A7A", "#74CDBE", "#F7B3CB", "#FFF4DC", "#9AD0F2")

# Taille des engins, en pixels, quand le ciel n'est pas encombré
TAILLES = {BALLON: 35, CERF_VOLANT: 44, MONTGOLFIERE: 90}

# Montgolfière : demi-largeur du ballon et hauteur totale, en parts de sa taille, et
# plus petite nacelle
DEMI_MONTGOLFIERE = 0.36
HAUTEUR_MONTGOLFIERE = 1.02
NACELLE_MIN = 0.20

# Nombre d'images de l'ondulation d'une queue : assez pour ne pas les distinguer
IMAGES_QUEUE = 48


# 1 -- Aspect d'un engin -------------------------------------------------------


@dataclass(frozen=True, slots=True)
class Aspect:
    """Engin d'un voyage, et ses couleurs."""

    engin: str
    couleur: str
    compagnon: str
    motif: int
    phase: float


def aspect_du_voyage(voyage: Voyage, couleur: str) -> Aspect:
    """
    Choisit l'aspect d'un voyage, toujours le même.

    couleur : celle de son continent.
    """

    hasard = random.Random(f"{voyage.clef} {voyage.nom}")
    return Aspect(
        engin=voyage.engin,
        couleur=couleur,
        compagnon=hasard.choice(COMPAGNONS),
        motif=hasard.randrange(cv.N_MOTIFS),
        phase=hasard.uniform(0, math.tau),
    )


def encombrement(engin: str, taille: float, nacelle: float = 0) -> tuple[float, float]:
    """Demi-largeur et demi-hauteur d'un engin, autour de son centre."""

    if engin == MONTGOLFIERE:
        demi = max(DEMI_MONTGOLFIERE * taille, nacelle / 2)
        return demi, HAUTEUR_MONTGOLFIERE * taille / 2
    if engin == CERF_VOLANT:
        return 0.40 * taille, 0.58 * taille
    return 0.42 * taille, 0.55 * taille


# 2 -- Peinture ----------------------------------------------------------------


def _tresser(painter: QPainter, images: Images, panier: QRectF, echelle: float) -> None:
    """Tresse l'osier d'une nacelle, et borde son haut de cuir."""

    toile = images.lumiere.toile
    painter.save()
    contour = QPainterPath()
    contour.addRoundedRect(panier.adjusted(1, 1, -1, -1), 3 * echelle, 3 * echelle)
    painter.setClipPath(contour, Qt.ClipOperation.IntersectClip)
    n_rangs = max(3, round(panier.height() / (5.5 * echelle)))
    haut = panier.height() / n_rangs
    n = max(4, round(panier.width() / (9 * echelle)))
    large = panier.width() / n
    for rang in range(n_rangs):
        y = panier.top() + (rang + 0.5) * haut
        for k in range(-1, n + 1):
            # Un brin sur deux passe devant le montant
            x = panier.left() + (k + 0.5 * (rang % 2)) * large
            painter.setPen(crayon(avec_alpha(toile("#7A5330"), 105), 0.34 * haut))
            painter.drawLine(
                QPointF(x + 0.16 * large, y + 0.26 * haut),
                QPointF(x + 0.84 * large, y + 0.26 * haut),
            )
            painter.setPen(crayon(avec_alpha(toile("#F3D9A8"), 190), 0.34 * haut))
            painter.drawLine(
                QPointF(x + 0.16 * large, y - 0.10 * haut),
                QPointF(x + 0.84 * large, y - 0.10 * haut),
            )
    painter.restore()
    bord = 4.2 * echelle
    painter.setPen(crayon(toile("#5E3A22"), 0.9 * echelle))
    painter.setBrush(toile("#93592F"))
    painter.drawRoundedRect(
        QRectF(panier.left() - 1, panier.top() - 0.3 * bord, panier.width() + 2, bord),
        bord / 2,
        bord / 2,
    )
    painter.setPen(Qt.PenStyle.NoPen)


def peindre_engin(
    painter: QPainter,
    images: Images,
    aspect: Aspect,
    centre: QPointF,
    taille: float,
    nacelle: float = 0,
) -> None:
    """Peint un engin sans son fil, sous la lumière du moment."""

    toile = images.lumiere.toile
    couleur, compagnon = toile(aspect.couleur), toile(aspect.compagnon)
    if aspect.engin == BALLON:
        bl.dessiner_ballon(painter, centre, taille, couleur)
        return
    if aspect.engin == CERF_VOLANT:
        cv.dessiner_cerf_volant(
            painter, centre, taille, couleur, compagnon, aspect.motif
        )
        return

    # Les panneaux de toile alternent les deux couleurs : celle du continent domine
    haut = centre - QPointF(0, HAUTEUR_MONTGOLFIERE * taille / 2)
    ballon = Montgolfiere(
        taille=taille,
        epaisseur_contour=max(0.7, 1.6 * taille / 160),
        epaisseur_cordes=max(0.6, 1.4 * taille / 160),
        couleur_ballon=couleur,
        couleur_ballon_secondaire=compagnon,
        couleur_ballon_centre=melanger(couleur, "#FFFFFF", 0.16),
        couleur_nacelle=toile("#B98A55"),
        couleur_nacelle_claire=toile("#E2BE8A"),
        couleur_cordes=toile("#5F4A3A"),
        couleur_contour=melanger(couleur, "#231A2C", 0.55),
        nombre_bandes=9 if taille > 60 else 7,
        afficher_tressage=False,
    )
    panier = ballon.dessiner(
        painter, haut, largeur_nacelle=nacelle, phase_flamme=aspect.phase
    )
    if panier.height() > 7:
        _tresser(painter, images, panier, taille / 160)

    # La nuit, le brûleur éclaire la toile de l'intérieur
    nuit = images.palette["nuit"]
    if nuit > 0.02:
        foyer = haut + QPointF(0, 0.60 * taille)
        lueur = QRadialGradient(foyer, 0.58 * taille)
        lueur.setColorAt(0.0, QColor(255, 206, 120, round(165 * nuit)))
        lueur.setColorAt(0.55, QColor(255, 168, 84, round(70 * nuit)))
        lueur.setColorAt(1.0, QColor(255, 150, 70, 0))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(lueur)
        painter.drawEllipse(
            haut + QPointF(0, 0.41 * taille), 0.355 * taille, 0.405 * taille
        )


def image_engin(
    images: Images, aspect: Aspect, taille: float, nacelle: float, ratio: float
) -> tuple[QPixmap, QPointF]:
    """Image d'un engin, et place de son centre dans celle-ci."""

    demi_x, demi_y = encombrement(aspect.engin, taille, nacelle)
    centre = QPointF(1.16 * demi_x + 2, 1.22 * demi_y + 2)
    zone = QRectF(0, 0, 2 * centre.x(), 2 * centre.y())
    phase = aspect.phase if aspect.engin == MONTGOLFIERE else 0
    image = images.image(
        (
            "engin",
            aspect.engin,
            aspect.couleur,
            aspect.compagnon if aspect.engin != BALLON else "",
            aspect.motif if aspect.engin == CERF_VOLANT else 0,
            phase,
            round(taille, 1),
            round(nacelle, 1),
        ),
        zone.size(),
        # Plus fine que l'écran : penchée par le vent, elle reste nette
        ratio * 1.2,
        lambda p: peindre_engin(p, images, aspect, centre, taille, nacelle),
    )
    return image, centre


def image_queue(
    images: Images, aspect: Aspect, taille: float, temps: float, ratio: float
) -> tuple[QPixmap, QPointF]:
    """
    Image de la queue d'un cerf-volant, et place de son attache dans celle-ci.

    Son ondulation est faite d'images qui se suivent, gardées d'un tour à l'autre.
    """

    etape = round(temps / math.tau * IMAGES_QUEUE) % IMAGES_QUEUE
    longueur = 0.80 * taille
    attache = QPointF(0.62 * longueur + 2, 0.12 * longueur + 2)
    toile = images.lumiere.toile
    vent = 0.34 if math.sin(aspect.phase) > 0 else -0.34

    def dessin(p: QPainter) -> None:
        cv.dessiner_queue(
            p,
            attache,
            longueur,
            math.tau * etape / IMAGES_QUEUE,
            (toile(aspect.couleur), toile(aspect.compagnon)),
            vent,
        )

    image = images.image(
        (
            "engin",
            "queue",
            aspect.couleur,
            aspect.compagnon,
            vent,
            etape,
            round(taille, 1),
        ),
        QSizeF(2 * attache.x(), 1.28 * longueur + 4),
        ratio,
        dessin,
    )
    return image, attache


# 3 -- Fil, ombre et bande du sol ----------------------------------------------


def dessiner_fil(
    painter: QPainter,
    images: Images,
    depart: QPointF,
    piquet: QPointF,
    vent: float,
    epaisseur: float,
    alpha: int,
) -> None:
    """Dessine le fil d'un engin, tendu jusqu'à son piquet."""

    dx, dy = piquet.x() - depart.x(), piquet.y() - depart.y()
    fil = QPainterPath(depart)
    fil.cubicTo(
        depart + QPointF(0.06 * dx + vent, 0.40 * dy),
        depart + QPointF(0.62 * dx - vent, 0.80 * dy),
        piquet,
    )
    nuit = images.palette["nuit"]
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(
        crayon(avec_alpha(melanger("#33415F", "#D6DEF4", nuit), alpha), epaisseur)
    )
    painter.drawPath(fil)


def dessiner_piquet(painter: QPainter, images: Images, pied: QPointF, u: float) -> None:
    """Dessine le piquet qui retient un fil, au jour du départ."""

    painter.setPen(crayon(images.lumiere("#5E3E28"), 2.6 * u))
    painter.drawLine(pied, pied - QPointF(0, 4.6 * u))
    painter.setPen(crayon(images.lumiere("#C79A6A"), 1.2 * u))
    painter.drawLine(pied - QPointF(0.4 * u, 0), pied - QPointF(0.4 * u, 4.4 * u))


def dessiner_bande(
    painter: QPainter,
    images: Images,
    couleur: str,
    gauche: float,
    droite: float,
    y: float,
    u: float,
) -> None:
    """Dessine le ruban qui couvre les jours du voyage, au bord de la poutre."""

    large = max(droite - gauche, 2.6 * u)
    zone = QRectF((gauche + droite - large) / 2, y - 1.4 * u, large, 4.2 * u)
    teinte = images.lumiere.toile(couleur)
    painter.setPen(crayon(melanger(teinte, "#1A1430", 0.45), 0.7 * u))
    painter.setBrush(melanger(teinte, "#FFFFFF", 0.12))
    painter.drawRoundedRect(zone, 1.4 * u, 1.4 * u)


def dessiner_halo(
    painter: QPainter, images: Images, centre: QPointF, taille: float, force: float
) -> None:
    """Dessine la lueur d'une montgolfière dans la nuit, derrière elle."""

    cote = 100

    def dessin(p: QPainter) -> None:
        halo = QRadialGradient(QPointF(cote / 2, cote / 2), cote / 2)
        halo.setColorAt(0.0, QColor(255, 196, 110, 105))
        halo.setColorAt(0.5, QColor(255, 176, 92, 48))
        halo.setColorAt(1.0, QColor(255, 160, 80, 0))
        p.fillRect(QRectF(0, 0, cote, cote), halo)

    image = images.image(("halo",), QSizeF(cote, cote), 1.0, dessin)
    rayon = 0.80 * taille
    zone = QRectF(centre.x() - rayon, centre.y() - 0.78 * taille, 2 * rayon, 2 * rayon)
    painter.save()
    painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
    painter.setOpacity(force)
    painter.drawPixmap(zone, image, QRectF(image.rect()))
    painter.restore()


def dessiner_ombre(
    painter: QPainter, x: float, y: float, demi: float, force: float
) -> None:
    """Dessine l'ombre douce d'une montgolfière sur les champs."""

    painter.save()
    painter.translate(x, y)
    painter.scale(1, 0.16)
    ombre = QRadialGradient(QPointF(0, 0), demi)
    ombre.setColorAt(0.0, QColor(18, 34, 40, round(80 * force)))
    ombre.setColorAt(0.6, QColor(18, 34, 40, round(46 * force)))
    ombre.setColorAt(1.0, QColor(18, 34, 40, 0))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(ombre)
    painter.drawEllipse(QPointF(0, 0), demi, demi)
    painter.restore()
