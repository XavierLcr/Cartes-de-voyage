################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_2                                           #
# Onglet 2 – Couleurs et dessins communs (billets, drapeaux, étiquettes)       #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from functools import lru_cache
from zlib import crc32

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
    ENCRE,
    contraste,
    generer_couleur_aleatoire_hex,
    interpoler_couleurs,
    recuperer_drapeau_icon,
    renvoyer_couleur_texte,
    texte_sur_vive,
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

# Étoiles de la note d'un voyage
LAITON = QColor("#DDA43A")

# Inclinaison du talon détaché d'un voyage effectué, en degrés
ANGLE_TALON = -4.0

# Nombre de couleurs tirées du thème des cartes, à répartir entre les éléments
COULEURS_THEME = 60


# 1 -- Couleurs ----------------------------------------------------------------


def melanger(couleur_1, couleur_2, part: float) -> QColor:
    """Mélange deux couleurs ; `part` est le poids de la seconde."""

    return interpoler_couleurs(
        [couleur_1, couleur_2], poids=[1 - part, part], espace="rvb"
    )


def couleurs_onglet(style: int, teinte=None, nuances=None, sombre=False) -> dict:
    """
    Donne les couleurs de l'onglet selon le style de l'application.

    Avec le thème des cartes (style 0), les cadres gardent les couleurs de
    l'application claire ou sombre : seuls les petits éléments prennent celles du
    thème, par ``couleur_element``.

    sombre : indique si l'application est sombre, sous le thème des cartes.
    """

    theme = []
    if style == 0:
        theme = [
            QColor(
                generer_couleur_aleatoire_hex(
                    preset=nuances or {}, teintes_autorisees=teinte
                )
            )
            for _ in range(COULEURS_THEME)
        ]
        style = 2 if sombre else 1

    clair = style == 1
    fond = QColor("#FFFFFF" if clair else "#1C2636")
    texte = QColor(renvoyer_couleur_texte(style=style, couleur=fond.name()))
    accent = QColor(COULEURS_INTERFACE["accent"])
    secondaire = QColor(COULEURS_INTERFACE["secondaire"])

    # Un peu éclaircies, pour ressortir sur le fond sombre
    vives = {
        continent: melanger(couleur, "#FFFFFF", 0 if clair else 0.18)
        for continent, couleur in COULEURS_CONTINENTS.items()
    }

    # Sur un fond sombre, les teintes douces doivent rester assez marquées.
    part_fond = 0.62 if clair else 0.45

    return {
        "sombre": not clair,
        "theme": theme,
        "fond": fond,
        "fond_doux": melanger(fond, accent, 0.11),
        # Un peu plus foncé que les billets, pour qu'ils s'en détachent
        "panneau": melanger(
            fond, accent if clair else "#05080F", 0.09 if clair else 0.38
        ),
        "bord": melanger(fond, texte, 0.17),
        "texte": texte,
        "texte_doux": melanger(texte, fond, 0.38),
        "accent": accent,
        "secondaire": secondaire,
        "alerte": QColor(COULEURS_INTERFACE["alerte"]),
        "accent_doux": melanger(accent, fond, part_fond),
        "talon_bloc": melanger(fond, accent, 0.24),
        "secondaire_doux": melanger(secondaire, fond, part_fond),
        "vives": vives,
        "douces": {
            continent: melanger(couleur, fond, part_fond)
            for continent, couleur in vives.items()
        },
    }


def couleur_element(couleurs: dict, clef, defaut=None) -> QColor | None:
    """
    Donne la couleur d'un petit élément : un voyage, un pays, un lieu...

    Avec le thème des cartes, chaque élément garde celle que lui vaut sa clef.
    Sinon, c'est la couleur par défaut.
    """

    theme = couleurs["theme"]
    return theme[crc32(str(clef).encode()) % len(theme)] if theme else defaut


def couleurs_pastille(couleurs: dict, clef, nom: str = "accent") -> tuple:
    """
    Donne les couleurs d'une petite pastille : contour, fond et texte.

    nom : couleur de l'interface à utiliser sans le thème des cartes.
    """

    vive = couleur_element(couleurs, clef)
    if vive is None:
        fond = couleurs[f"{nom}_doux"]
        return couleurs[nom], fond, couleur_lisible(fond)

    return melanger(vive, couleurs["texte"], 0.45), vive, texte_sur_vive(vive)


def couleur_lisible(fond: QColor) -> QColor:
    """Donne du blanc ou un bleu nuit, selon le fond."""

    luminosite = 0.299 * fond.redF() + 0.587 * fond.greenF() + 0.114 * fond.blueF()
    return QColor("#2C3350") if luminosite > 0.6 else QColor("#FFFFFF")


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


def silhouette_avion(rayon: float) -> QPolygonF:
    """Donne le contour d'un avion vu de dessus, nez à droite."""

    moitie = [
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
    contour = moitie + [(x, -y) for x, y in reversed(moitie[1:-1])]
    return QPolygonF([QPointF(x * rayon, y * rayon) for x, y in contour])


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

    painter.drawPolygon(silhouette_avion(r))
    painter.restore()


def dessiner_place_cachet(
    painter: QPainter,
    centre: QPointF,
    rayon: float,
    couleur: QColor,
    maison: bool = False,
):
    """
    Dessine la place, encore vide, du cachet d'un voyage à venir.

    maison : il s'agit d'un futur lieu de vie.
    """

    encre = QColor(couleur)
    encre.setAlpha(150)
    trait = QPen(encre, 1.3, Qt.PenStyle.CustomDashLine, Qt.PenCapStyle.RoundCap)
    trait.setDashPattern([2.4, 2.6])

    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(trait)
    painter.drawEllipse(centre, rayon, rayon)

    # Le même motif que sur le cachet, à peine visible
    encre.setAlpha(70)
    motif = QPainterPath()
    if maison:
        motif = silhouette_maison(rayon * 0.5)
    else:
        motif.addPolygon(silhouette_avion(rayon * 0.5))
        motif.closeSubpath()
    painter.fillPath(motif.translated(centre), encre)


# 5 -- Billet ------------------------------------------------------------------


def contour_billet(zone: QRectF, x_talon: float, rayon=9.0, encoche=5.0):
    """Donne le contour d'un billet, avec une encoche de chaque côté du talon."""

    billet = QPainterPath()
    billet.addRoundedRect(zone, rayon, rayon)
    trous = QPainterPath()
    trous.addEllipse(QPointF(x_talon, zone.top()), encoche, encoche)
    trous.addEllipse(QPointF(x_talon, zone.bottom()), encoche, encoche)
    return billet.subtracted(trous)


@lru_cache(maxsize=32)
def morceaux_billet(largeur: float, hauteur: float, x_talon: float) -> tuple:
    """Talon et reste d'un billet, déchirés le long des dents de la perforation."""

    contour = contour_billet(QRectF(0, 0, largeur, hauteur), x_talon)
    n = round(hauteur / 3.4)
    dents = [
        QPointF(x_talon + (0.9 if i % 2 else -0.9), hauteur * i / n)
        for i in range(n + 1)
    ]
    gauche = QPainterPath()
    gauche.addPolygon(QPolygonF([QPointF(-9, 0), *dents, QPointF(-9, hauteur)]))
    gauche.closeSubpath()

    return contour.intersected(gauche), contour.subtracted(gauche)


def pencher_talon(painter: QPainter, zone: QRectF, largeur_talon: float):
    """Place le dessin sur un talon détaché, qui ne tient plus que par le bas."""

    pivot = QPointF(zone.left() + largeur_talon, zone.bottom() - 5)
    painter.translate(pivot)
    painter.rotate(ANGLE_TALON)
    painter.translate(-pivot)


def couleurs_billet(couleurs: dict, clef, continent: str, plein: bool) -> dict:
    """
    Donne les couleurs d'un billet : papier, talon, perforation, bord et textes.

    clef : identifiant qui donne sa couleur au billet, avec le thème des cartes.
    plein : tout le billet prend sa couleur, et non son seul talon.
    """

    vive = couleur_element(couleurs, clef, defaut=couleurs["vives"][continent])
    if not plein:
        # Une couleur du thème trop proche du papier est renforcée pour l'encre.
        encre = vive
        if couleurs["theme"] and contraste(vive, couleurs["fond"]) < 2:
            encre = melanger(vive, couleurs["texte"], 0.5)

        return {
            "papier": couleurs["fond"],
            "talon": vive if couleurs["theme"] else couleurs["douces"][continent],
            "perforation": melanger(vive, couleurs["fond"], 0.4),
            "bord": couleurs["bord"],
            "bord_survol": encre,
            "texte": couleurs["texte"],
            "texte_doux": couleurs["texte_doux"],
            "cachet": encre,
            "etoiles": encre if couleurs["theme"] else LAITON,
            "jauge": vive,
            "jauge_vide": couleurs["douces"][continent],
        }

    texte = texte_sur_vive(vive)
    return {
        "papier": vive,
        "talon": melanger(vive, ENCRE, 0.28),
        "perforation": melanger(vive, texte, 0.55),
        "bord": melanger(vive, ENCRE, 0.28),
        "bord_survol": melanger(vive, ENCRE, 0.6),
        "texte": texte,
        "texte_doux": melanger(texte, vive, 0.08),
        "cachet": texte,
        "etoiles": texte,
        "jauge": texte,
        "jauge_vide": melanger(vive, texte, 0.3),
    }


def teinter_a_venir(couleurs: dict) -> dict:
    """Colore un peu le papier et le bord d'un élément qui n'a pas encore eu lieu."""

    return couleurs | {
        "papier": melanger(couleurs["papier"], couleurs["jauge"], 0.13),
        "bord": melanger(couleurs["bord"], couleurs["jauge"], 0.45),
    }


def dessiner_billet(
    painter: QPainter,
    zone: QRectF,
    largeur_talon: float,
    couleurs: dict,
    survol: bool,
    detache: bool = False,
):
    """
    Dessine un billet vierge : ombre, papier, talon coloré et perforation.

    couleurs : celles renvoyées par ``couleurs_billet``.
    detache : le talon est à moitié arraché, comme après un contrôle.
    """

    if detache:
        _dessiner_billet_detache(painter, zone, largeur_talon, couleurs, survol)
        return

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


def _dessiner_billet_detache(
    painter: QPainter,
    zone: QRectF,
    largeur_talon: float,
    couleurs: dict,
    survol: bool,
):
    """Dessine un billet dont le talon est à moitié arraché."""

    talon, reste = morceaux_billet(zone.width(), zone.height(), largeur_talon)
    bord = QPen(couleurs["bord_survol" if survol else "bord"], 1.0)

    for morceau, papier in ((reste, "papier"), (talon, "talon")):
        painter.save()
        if morceau is talon:
            pencher_talon(painter, zone, largeur_talon)
        painter.translate(zone.topLeft())
        painter.setPen(Qt.PenStyle.NoPen)
        for decalage, alpha in ((2.2, 12), (1.2, 20)):
            painter.setBrush(QColor(30, 35, 70, alpha + (10 if survol else 0)))
            painter.drawPath(morceau.translated(0, decalage))
        painter.setBrush(couleurs[papier])
        painter.setPen(bord)
        painter.drawPath(morceau)
        painter.restore()
