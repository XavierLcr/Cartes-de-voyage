################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_2                                           #
# Onglet 2 – Couleurs et dessins communs (billets, drapeaux, étiquettes)       #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from functools import lru_cache

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QColor,
    QFont,
    QFontMetricsF,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
    QPolygonF,
)

from _0_Utilitaires._0_2_fonctions_graphiques import (
    COULEURS_CONTINENTS,
    interpoler_couleurs,
    recuperer_drapeau_icon,
    renvoyer_couleur_texte,
    renvoyer_couleur_widget,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_36_maison import silhouette_maison

# Continent dont la couleur, grise, sert aux pays sans continent
CONTINENT_INCONNU = "Antarctica"

# Couleurs de l'interface : éléments choisis, éléments secondaires et retrait
COULEURS_INTERFACE = {
    "accent": "#5B7FD1",
    "secondaire": "#9A63C4",
    "alerte": "#D9657F",
}


# 1 -- Couleurs ----------------------------------------------------------------


def melanger(couleur_1, couleur_2, part: float) -> QColor:
    """Mélange deux couleurs ; `part` est le poids de la seconde."""

    return interpoler_couleurs(
        [couleur_1, couleur_2], poids=[1 - part, part], espace="rvb"
    )


def couleurs_onglet(style: int, teinte=None, nuances=None) -> dict:
    """Donne les couleurs des cartes de l'onglet selon le style de l'application."""

    parametres = {"style": style, "teinte": teinte, "nuances": nuances or {}}

    fond = renvoyer_couleur_widget(**parametres, clair="#FFFFFF", sombre="#1C2636")
    texte = QColor(renvoyer_couleur_texte(style=style, couleur=fond))
    vives = {
        continent: QColor(
            renvoyer_couleur_widget(
                **parametres,
                clair=couleur,
                # Un peu éclaircie, pour ressortir sur le fond sombre
                sombre=melanger(couleur, "#FFFFFF", 0.18).name(),
            )
        )
        for continent, couleur in COULEURS_CONTINENTS.items()
    }
    interface = {
        nom: QColor(
            renvoyer_couleur_widget(**parametres, clair=couleur, sombre=couleur)
        )
        for nom, couleur in COULEURS_INTERFACE.items()
    }

    # Sur un fond sombre, les teintes douces doivent rester assez marquées.
    clair = QColor(fond).lightnessF() > 0.5
    part_fond = 0.62 if clair else 0.45

    return {
        "fond": QColor(fond),
        "fond_doux": melanger(fond, interface["accent"], 0.11),
        # Un peu plus foncé que les billets, pour qu'ils s'en détachent
        "panneau": melanger(
            fond, interface["accent"] if clair else "#05080F", 0.09 if clair else 0.38
        ),
        "bord": melanger(fond, texte, 0.17),
        "texte": texte,
        "texte_doux": melanger(texte, fond, 0.38),
        **interface,
        "accent_doux": melanger(interface["accent"], fond, part_fond),
        "talon_bloc": melanger(fond, interface["accent"], 0.24),
        "secondaire_doux": melanger(interface["secondaire"], fond, part_fond),
        "vives": vives,
        "douces": {
            continent: melanger(couleur, fond, part_fond)
            for continent, couleur in vives.items()
        },
    }


def couleur_lisible(fond: QColor) -> QColor:
    """Donne du blanc ou un bleu nuit, selon le fond."""

    luminosite = 0.299 * fond.redF() + 0.587 * fond.greenF() + 0.114 * fond.blueF()
    return QColor("#2C3350") if luminosite > 0.6 else QColor("#FFFFFF")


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


# 2 -- Drapeaux ----------------------------------------------------------------


@lru_cache(maxsize=None)
def charger_drapeau(chemin: str, pays: str) -> QPixmap | None:
    """Charge un drapeau la première fois qu'il est affiché.

    Les charger tous à l'ouverture de l'application prendrait plusieurs secondes.
    """

    return recuperer_drapeau_icon(
        chemin=chemin, pays=pays, taille=96, fallback_onu=True, icone=False
    )


def dessiner_drapeau(painter: QPainter, zone: QRectF, drapeau: QPixmap | None):
    """Dessine un drapeau aux coins arrondis, au centre de la zone."""

    if drapeau is None or drapeau.isNull():
        return

    facteur = min(zone.width() / drapeau.width(), zone.height() / drapeau.height())
    cadre = QRectF(0, 0, drapeau.width() * facteur, drapeau.height() * facteur)
    cadre.moveCenter(zone.center())

    contour = QPainterPath()
    contour.addRoundedRect(cadre, 2.5, 2.5)

    painter.save()
    painter.setRenderHints(
        QPainter.RenderHint.Antialiasing | QPainter.RenderHint.SmoothPixmapTransform
    )
    painter.setClipPath(contour, Qt.ClipOperation.IntersectClip)
    painter.drawPixmap(cadre, drapeau, QRectF(drapeau.rect()))
    painter.restore()

    # Fin liseré, utile pour les drapeaux à bord blanc
    painter.setPen(QPen(QColor(40, 50, 80, 70), 0.8))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawPath(contour)


# 3 -- Éléments simples --------------------------------------------------------


def police(base: QFont, taille: float, graisse=QFont.Weight.Normal) -> QFont:
    """Décline la police de l'interface, avec une taille en pixels."""

    resultat = QFont(base)
    resultat.setPixelSize(round(taille))
    resultat.setWeight(graisse)
    return resultat


def ecrire(
    painter: QPainter,
    zone: QRectF,
    texte: str,
    fonte: QFont,
    couleur: QColor,
    alignement=Qt.AlignmentFlag.AlignLeft,
):
    """Écrit une ligne, coupée par des points de suspension si elle est longue."""

    painter.setFont(fonte)
    painter.setPen(couleur)
    painter.drawText(
        zone,
        int(alignement | Qt.AlignmentFlag.AlignVCenter | Qt.TextFlag.TextSingleLine),
        QFontMetricsF(fonte).elidedText(
            texte, Qt.TextElideMode.ElideRight, zone.width()
        ),
    )


def dessiner_chevron(painter: QPainter, centre: QPointF, ouvert: bool, couleur: QColor):
    """Dessine la flèche d'ouverture : vers la droite, ou vers le bas."""

    painter.save()
    painter.translate(centre)
    painter.rotate(90 if ouvert else 0)
    painter.setPen(
        QPen(
            couleur,
            1.7,
            Qt.PenStyle.SolidLine,
            Qt.PenCapStyle.RoundCap,
            Qt.PenJoinStyle.RoundJoin,
        )
    )
    painter.drawPolyline(QPolygonF([QPointF(-2, -4), QPointF(2, 0), QPointF(-2, 4)]))
    painter.restore()


def dessiner_croix(painter: QPainter, centre: QPointF, taille: float, couleur: QColor):
    """Dessine la petite croix de suppression d'une étiquette."""

    painter.setPen(QPen(couleur, 1.6, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
    d = taille / 2
    painter.drawLine(centre + QPointF(-d, -d), centre + QPointF(d, d))
    painter.drawLine(centre + QPointF(-d, d), centre + QPointF(d, -d))


def dessiner_coche(painter: QPainter, zone: QRectF, couleur: QColor):
    """Dessine une coche à main levée dans la zone."""

    painter.setPen(
        QPen(
            couleur,
            zone.width() * 0.15,
            Qt.PenStyle.SolidLine,
            Qt.PenCapStyle.RoundCap,
            Qt.PenJoinStyle.RoundJoin,
        )
    )
    painter.drawPolyline(
        QPolygonF(
            [
                zone.topLeft() + QPointF(zone.width() * x, zone.height() * y)
                for x, y in ((0.24, 0.53), (0.43, 0.72), (0.77, 0.30))
            ]
        )
    )


def dessiner_globe(painter: QPainter, centre: QPointF, rayon: float, couleur: QColor):
    """Dessine un petit globe au trait."""

    painter.setPen(QPen(couleur, 1.3))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawEllipse(centre, rayon, rayon)
    painter.drawEllipse(centre, rayon * 0.45, rayon)
    painter.drawLine(centre - QPointF(rayon, 0), centre + QPointF(rayon, 0))


def dessiner_compagnons(
    painter: QPainter, centre: QPointF, taille: float, couleur: QColor
):
    """Dessine deux silhouettes côte à côte."""

    painter.setPen(Qt.PenStyle.NoPen)
    for dx, echelle, alpha in ((0.24, 0.85, 130), (-0.14, 1.0, 255)):
        teinte = QColor(couleur)
        teinte.setAlpha(alpha)
        painter.setBrush(teinte)
        c, t = centre + QPointF(dx * taille, 0), taille * echelle
        painter.drawEllipse(c + QPointF(0, -0.20 * t), 0.17 * t, 0.17 * t)
        epaules = QPainterPath()
        epaules.moveTo(c + QPointF(-0.30 * t, 0.40 * t))
        epaules.arcTo(
            QRectF(c.x() - 0.30 * t, c.y() + 0.04 * t, 0.60 * t, 0.72 * t), 180, -180
        )
        epaules.closeSubpath()
        painter.drawPath(epaules)


def dessiner_epingle(painter: QPainter, centre: QPointF, taille: float):
    """Dessine une épingle de carte corail, et son ombre au sol."""

    painter.save()
    painter.translate(centre)
    painter.scale(taille, taille)
    painter.setPen(Qt.PenStyle.NoPen)

    painter.setBrush(QColor(40, 50, 80, 60))
    painter.drawEllipse(QPointF(0, 0.44), 0.18, 0.06)

    goutte = QPainterPath(QPointF(0, 0.45))
    goutte.cubicTo(-0.10, 0.20, -0.32, 0.06, -0.32, -0.16)
    goutte.arcTo(QRectF(-0.32, -0.48, 0.64, 0.64), 180, -180)
    goutte.cubicTo(0.32, 0.06, 0.10, 0.20, 0, 0.45)
    painter.setBrush(QColor("#E5738A"))
    painter.drawPath(goutte)
    painter.setBrush(QColor("#FFFFFF"))
    painter.drawEllipse(QPointF(0, -0.16), 0.13, 0.13)
    painter.restore()


# 4 -- Cachet postal -----------------------------------------------------------


def dessiner_cachet(
    painter: QPainter,
    centre: QPointF,
    rayon: float,
    angle: float,
    couleur: QColor,
    maison: bool = False,
    alpha: int = 125,
):
    """
    Dessine un cachet de voyage : deux cercles, un avion et des vagues.

    maison : remplace l'avion par une maison, pour un lieu de vie.
    alpha : opacité de l'encre.
    """

    encre = QColor(couleur)
    encre.setAlpha(alpha)

    painter.save()
    painter.translate(centre)
    painter.rotate(angle)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(QPen(encre, 1.3))
    painter.drawEllipse(QPointF(0, 0), rayon, rayon)
    painter.setPen(QPen(encre, 0.8, Qt.PenStyle.DotLine))
    painter.drawEllipse(QPointF(0, 0), rayon * 0.80, rayon * 0.80)

    # -- Vagues d'oblitération, à gauche ---------------------------------------
    painter.setPen(QPen(encre, 1.0))
    for y in (-0.42, 0.0, 0.42):
        vague = QPainterPath(QPointF(-rayon * 1.95, y * rayon))
        for i in range(2):
            x = -rayon * (1.95 - 0.43 * i)
            vague.quadTo(
                x + rayon * 0.11, (y - 0.22) * rayon, x + rayon * 0.215, y * rayon
            )
            vague.quadTo(
                x + rayon * 0.32, (y + 0.22) * rayon, x + rayon * 0.43, y * rayon
            )
        painter.drawPath(vague)

    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(encre)
    r = rayon * 0.58
    if maison:
        painter.drawPath(silhouette_maison(r * 0.9))
        painter.restore()
        return

    # -- Avion vu de dessus, nez à droite --------------------------------------
    avion = [
        (1.0, 0.0),
        (0.80, 0.12),
        (0.28, 0.14),
        (-0.22, 0.86),
        (-0.46, 0.86),
        (-0.20, 0.14),
        (-0.62, 0.11),
        (-0.82, 0.38),
        (-1.0, 0.38),
        (-0.86, 0.0),
    ]
    contour = avion + [(x, -y) for x, y in reversed(avion[1:-1])]
    painter.drawPolygon(QPolygonF([QPointF(x * r, y * r) for x, y in contour]))
    painter.restore()


# 5 -- Billet ------------------------------------------------------------------


def contour_billet(zone: QRectF, x_talon: float, rayon=9.0, encoche=5.0):
    """Donne le contour d'un billet, avec une encoche de chaque côté du talon."""

    billet = QPainterPath()
    billet.addRoundedRect(zone, rayon, rayon)
    trous = QPainterPath()
    trous.addEllipse(QPointF(x_talon, zone.top()), encoche, encoche)
    trous.addEllipse(QPointF(x_talon, zone.bottom()), encoche, encoche)
    return billet.subtracted(trous)


def couleurs_billet(couleurs: dict, continent: str, plein: bool) -> dict:
    """
    Donne les couleurs d'un billet : papier, talon, perforation, bord et textes.

    plein : tout le billet prend la couleur du continent, et non son seul talon.
    """

    vive = couleurs["vives"][continent]
    if not plein:
        return {
            "papier": couleurs["fond"],
            "talon": couleurs["douces"][continent],
            "perforation": melanger(vive, couleurs["fond"], 0.4),
            "bord": couleurs["bord"],
            "bord_survol": vive,
            "texte": couleurs["texte"],
            "texte_doux": couleurs["texte_doux"],
            "cachet": vive,
        }

    # Du blanc tant qu'il se lit bien, sinon un bleu nuit
    texte = QColor("#FFFFFF")
    if contraste(texte, vive) < 3.5:
        texte = QColor("#1B2038")

    return {
        "papier": vive,
        "talon": melanger(vive, "#1B2038", 0.28),
        "perforation": melanger(vive, texte, 0.55),
        "bord": melanger(vive, "#1B2038", 0.28),
        "bord_survol": melanger(vive, "#1B2038", 0.6),
        "texte": texte,
        "texte_doux": melanger(texte, vive, 0.08),
        "cachet": texte,
    }


def dessiner_billet(
    painter: QPainter,
    zone: QRectF,
    largeur_talon: float,
    couleurs: dict,
    survol: bool,
):
    """
    Dessine un billet vierge : ombre, papier, talon coloré et perforation.

    couleurs : celles renvoyées par ``couleurs_billet``.
    """

    x_talon = zone.left() + largeur_talon
    contour = contour_billet(zone, x_talon)

    # -- Ombre -----------------------------------------------------------------
    painter.setPen(Qt.PenStyle.NoPen)
    for decalage, alpha in ((2.2, 12), (1.2, 20)):
        painter.setBrush(QColor(30, 35, 70, alpha + (10 if survol else 0)))
        painter.drawPath(contour.translated(0, decalage))

    # -- Papier et talon -------------------------------------------------------
    painter.setBrush(couleurs["papier"])
    painter.drawPath(contour)
    talon = QPainterPath()
    talon.addRect(QRectF(zone.left(), zone.top(), largeur_talon, zone.height()))
    painter.setBrush(couleurs["talon"])
    painter.drawPath(contour.intersected(talon))

    # -- Perforation -----------------------------------------------------------
    painter.setPen(
        QPen(
            couleurs["perforation"],
            1.4,
            Qt.PenStyle.DotLine,
            Qt.PenCapStyle.RoundCap,
        )
    )
    painter.drawLine(
        QPointF(x_talon, zone.top() + 8), QPointF(x_talon, zone.bottom() - 7)
    )

    # -- Bord ------------------------------------------------------------------
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(QPen(couleurs["bord_survol" if survol else "bord"], 1.0))
    painter.drawPath(contour)
