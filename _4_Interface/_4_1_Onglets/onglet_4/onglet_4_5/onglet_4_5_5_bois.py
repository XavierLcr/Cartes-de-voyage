################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_5                                #
# Onglet 4.5.5 – Poutre du temps et panneaux des lieux de vie                  #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import math
import random
from collections.abc import Callable
from datetime import date

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QColor,
    QFont,
    QFontMetricsF,
    QLinearGradient,
    QPainter,
    QPainterPath,
)

from _0_Utilitaires._0_02_couleurs import avec_alpha, melanger
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_5.onglet_4_5_1_calculs import (
    graduer_annees,
    graduer_mois,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_5.onglet_4_5_2_cadre import (
    Cadre,
    Images,
)
from _4_Interface._4_3_Dessins._4_3_0_outils import courbe, crayon
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_36_maison import silhouette_maison

# Bois, de l'ombre à la lumière, et couleur des textes gravés
BOIS = ("#8A5A34", "#C08A54", "#DDAE74")
GRAVURE = "#43240F"
POLICE = "Palatino Linotype"


# 1 -- Bois et gravure ---------------------------------------------------------


def _police(taille: float, graisse: QFont.Weight = QFont.Weight.Bold) -> QFont:
    """Police des inscriptions gravées."""
    fonte = QFont(POLICE)
    fonte.setPixelSize(max(8, round(taille)))
    fonte.setWeight(graisse)
    return fonte


def _graver(
    painter: QPainter,
    zone: QRectF,
    texte: str,
    fonte: QFont,
    images: Images,
    aligne=None,
) -> None:
    """Grave un texte : un filet clair en dessous donne le creux."""

    aligne = aligne or Qt.AlignmentFlag.AlignCenter
    painter.setFont(fonte)
    painter.setPen(avec_alpha(images.lumiere.toile("#FFE9C4"), 150))
    painter.drawText(zone.translated(0, 0.9), int(aligne), texte)
    painter.setPen(images.lumiere.toile(GRAVURE))
    painter.drawText(zone, int(aligne), texte)


def _planche(
    painter: QPainter,
    forme: QPainterPath,
    images: Images,
    u: float,
    graine: int,
    epaisseur: float = 0.0,
) -> None:
    """Remplit une forme de bois, avec ses veines et, au besoin, son épaisseur."""

    hasard, cadre, eclairer = (
        random.Random(graine),
        forme.boundingRect(),
        images.lumiere.toile,
    )
    sombre, moyen, clair = BOIS
    teinte = melanger(moyen, clair, 0.55)
    bois = QLinearGradient(0, cadre.top(), 0, cadre.bottom())
    bois.setColorAt(0.0, eclairer(melanger(teinte, "#FFE7BC", 0.36)))
    bois.setColorAt(0.25, eclairer(teinte))
    bois.setColorAt(1.0, eclairer(melanger(teinte, sombre, 0.30)))
    painter.setPen(Qt.PenStyle.NoPen)
    if epaisseur:
        painter.fillPath(forme.translated(0, epaisseur), eclairer(sombre))
    painter.fillPath(forme, bois)

    painter.save()
    painter.setClipPath(forme, Qt.ClipOperation.IntersectClip)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    n = max(3, round(cadre.height() / (6 * u)))
    points = max(4, round(cadre.width() / (34 * u)))
    for k in range(n):
        y = cadre.top() + cadre.height() * (k + 0.6) / n
        phase = hasard.uniform(0, 6)
        veine = [
            (
                cadre.left() + cadre.width() * j / points,
                y + 1.3 * u * math.sin(j * 0.8 + phase),
            )
            for j in range(points + 1)
        ]
        painter.setPen(
            crayon(avec_alpha(eclairer(sombre), 80 if k % 2 else 52), 0.9 * u)
        )
        painter.drawPath(courbe(veine))
    painter.restore()


# 2 -- Poutre du temps ---------------------------------------------------------


def dessiner_poutre(painter: QPainter, cadre: Cadre, images: Images) -> None:
    """Dessine la poutre, sans ses graduations."""

    poutre, u = cadre.poutre, cadre.u
    forme = QPainterPath()
    forme.addRect(poutre)
    forme = forme.intersected(cadre.contour)
    painter.setPen(Qt.PenStyle.NoPen)
    ombre = QLinearGradient(0, poutre.top() - 7 * u, 0, poutre.top())
    ombre.setColorAt(0.0, QColor(20, 30, 40, 0))
    ombre.setColorAt(1.0, QColor(20, 30, 40, 70))
    painter.fillRect(
        QRectF(poutre.left(), poutre.top() - 7 * u, poutre.width(), 7 * u), ombre
    )
    _planche(painter, forme, images, u, graine=4)

    # Arête du dessus, usée et plus claire
    painter.fillRect(
        QRectF(poutre.left(), poutre.top(), poutre.width(), 1.8 * u),
        images.lumiere.toile("#F2D29C"),
    )

    # Clous aux deux bouts
    for x in (poutre.left() + 13 * u, poutre.right() - 13 * u):
        for part in (0.28, 0.74):
            centre = QPointF(x, poutre.top() + part * poutre.height())
            painter.setBrush(images.lumiere("#4A3A34"))
            painter.drawEllipse(centre, 1.9 * u, 1.9 * u)
            painter.setBrush(avec_alpha("#FFFFFF", 120))
            painter.drawEllipse(centre - QPointF(0.6, 0.6) * u, 0.6 * u, 0.6 * u)


def _portee(cadre: Cadre, debut: date, fin: date) -> tuple[float, float]:
    """Abscisses d'une graduation, limitées à la période affichée."""

    return cadre.x_borne(debut.toordinal()), cadre.x_borne(fin.toordinal())


def _encoche(
    painter: QPainter, images: Images, x: float, haut: float, bas: float, u: float
):
    """Entaille verticale dans le bois."""

    painter.setPen(crayon(images.lumiere.toile("#5A3318"), 1.3 * u))
    painter.drawLine(QPointF(x, haut), QPointF(x, bas))
    painter.setPen(crayon(avec_alpha(images.lumiere.toile("#FFE9C4"), 130), 0.8 * u))
    painter.drawLine(QPointF(x + 1.2 * u, haut), QPointF(x + 1.2 * u, bas))


def _pas(largeur: float, voulue: float) -> int:
    """Nombre d'années à regrouper pour atteindre une largeur."""

    return next(
        (
            facteur * puissance
            for puissance in (1, 10, 100, 1000)
            for facteur in (1, 2, 5)
            if facteur * puissance * largeur >= voulue
        ),
        10000,
    )


def dessiner_graduations(
    painter: QPainter,
    cadre: Cadre,
    images: Images,
    noms_mois: Callable[[int, bool], str],
) -> None:
    """
    Grave les mois et les années, aussi nombreux que la place le permet.

    noms_mois : fonction qui donne le nom d'un mois, entier ou abrégé.
    """

    poutre, u = cadre.poutre, cadre.u
    debut, fin = (
        date.fromordinal(max(1, round(jour))) for jour in (cadre.debut, cadre.fin - 1)
    )
    annees = graduer_annees(debut, max(debut, fin))
    largeur_mois = (cadre.droite - cadre.gauche) / (cadre.fin - cadre.debut) * 30.4
    fonte = _police(12.5 * u)
    mesure = QFontMetricsF(fonte)
    grande = _police(14 * u)
    haut, milieu = poutre.top() + 2 * u, poutre.top() + 23 * u

    # -- Beaucoup d'années : une encoche par an, un nombre quand il tient ------
    if largeur_mois < 17 * u:
        largeur = QFontMetricsF(grande).horizontalAdvance("0000") + 9 * u
        pas = _pas(largeur_mois * 12, largeur)
        cran = _pas(largeur_mois * 12, 6 * u)
        for g in annees:
            if g.annee % cran and g.annee % pas:
                continue
            a, b = _portee(cadre, g.debut, g.fin)
            if g.debut >= debut and g.annee % cran == 0:
                _encoche(
                    painter, images, a, haut, haut + (13 if pas == 1 else 9) * u, u
                )
            centre = (a + b) / 2
            if g.annee % pas or (b - a < largeur * 0.8 and pas == 1):
                continue
            zone = QRectF(centre - 40 * u, poutre.top() + 7 * u, 80 * u, 30 * u)
            _graver(painter, zone, str(g.annee), grande, images)
        return

    # -- Mois ------------------------------------------------------------------
    mois = graduer_mois(debut, max(debut, fin))
    place = largeur_mois - 7 * u
    entier = max(mesure.horizontalAdvance(noms_mois(m, False)) for m in range(1, 13))
    court = max(mesure.horizontalAdvance(noms_mois(m, True)) for m in range(1, 13))
    abrege = entier > place
    pas, creux = 1, 10
    if abrege:
        pas = next((p for p in (1, 2, 3, 6) if p * largeur_mois - 7 * u >= court), 12)
        # Un nom plus large que son mois passe sous les encoches voisines
        creux = 10 if pas == 1 else 5.5

    for g in mois:
        a, b = _portee(cadre, g.debut, g.fin)
        if g.debut > debut or (g.debut == debut and g.mois == 1):
            _encoche(painter, images, a, haut, haut + creux * u, u)
            if g.mois == 1:
                # Le trait qui sépare deux années laisse la place au nom du mois
                bas = haut + creux * u if pas == 1 else milieu - 1 * u
                _encoche(painter, images, a, bas, poutre.bottom() - 3 * u, u)
        nom = noms_mois(g.mois, abrege)
        # Un mois à peine entamé n'a pas la place de son nom
        largeur = (
            mesure.horizontalAdvance(nom) + 2 * u if pas == 1 else largeur_mois / 2
        )
        if (g.mois - 1) % pas or b - a < largeur:
            continue
        centre = (a + b) / 2
        zone = QRectF(centre - 60 * u, haut + 3 * u, 120 * u, milieu - haut - 2 * u)
        _graver(painter, zone, nom, fonte, images)

    # -- Années, sous leurs mois -----------------------------------------------
    for g in annees:
        a, b = _portee(cadre, g.debut, g.fin)
        texte = str(g.annee)
        if b - a >= QFontMetricsF(grande).horizontalAdvance(texte) + 6 * u:
            zone = QRectF(a, milieu - 2 * u, b - a, poutre.bottom() - milieu)
            _graver(painter, zone, texte, grande, images)


# 3 -- Panneaux des lieux de vie -----------------------------------------------

HAUTEUR_PLANCHE = 21
LARGEUR_ICONE = 19


def largeur_panneau(texte: str, place: float, u: float) -> float:
    """
    Largeur de la planche d'un panneau, pour la place disponible.

    Sans place pour quelques lettres, elle ne porte que sa petite maison.
    """

    voulue = QFontMetricsF(_police(12.5 * u)).horizontalAdvance(texte)
    voulue += (LARGEUR_ICONE + 17) * u
    seule = (LARGEUR_ICONE + 4) * u
    return min(voulue, place) if place >= 64 * u else seule


def dessiner_panneau(
    painter: QPainter,
    cadre: Cadre,
    images: Images,
    x: float,
    largeur: float,
    texte: str,
    etage: float = 0.0,
) -> QRectF:
    """
    Dessine un panneau de bois, planté en x devant la haie.

    etage : 1 pour un panneau planté plus haut, au-dessus de son voisin trop proche.

    Renvoie la place de sa planche.
    """

    u, lumiere = cadre.u, images.lumiere
    planche = QRectF(x - 5 * u, cadre.y_sol - 47 * u, largeur, HAUTEUR_PLANCHE * u)
    planche.translate(0, -(HAUTEUR_PLANCHE + 4) * u * etage)

    # -- Ombre au sol et poteau ------------------------------------------------
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(15, 30, 30, 70))
    painter.drawEllipse(QPointF(x + 4 * u, cadre.y_sol - 1.5 * u), 9 * u, 2.2 * u)
    poteau = QRectF(x - 2.4 * u, planche.top() - 5 * u, 4.8 * u, 0)
    poteau.setBottom(cadre.y_sol)
    bois = QLinearGradient(poteau.left(), 0, poteau.right(), 0)
    for place, couleur in ((0.0, "#A97B52"), (0.4, "#8A5F3E"), (1.0, "#5A3C28")):
        bois.setColorAt(place, lumiere(couleur))
    painter.setBrush(bois)
    painter.drawRoundedRect(poteau, 1.6 * u, 1.6 * u)

    # -- Planche, en pointe si elle porte un nom -------------------------------
    reste = largeur - (LARGEUR_ICONE + 4) * u
    pointe = max(0.0, min(8 * u, 0.4 * reste))
    forme = QPainterPath(planche.topLeft() + QPointF(1.5, 0.4) * u)
    forme.lineTo(planche.right() - pointe, planche.top())
    forme.lineTo(planche.right(), planche.center().y())
    forme.lineTo(planche.right() - pointe, planche.bottom())
    forme.lineTo(planche.left() + 0.6 * u, planche.bottom() - 0.5 * u)
    forme.closeSubpath()
    painter.fillPath(forme.translated(1.2 * u, 2.6 * u), QColor(12, 24, 48, 60))
    _planche(painter, forme, images, u, graine=len(texte), epaisseur=1.4 * u)

    # -- Maison et nom ---------------------------------------------------------
    centre = QPointF(planche.left() + (LARGEUR_ICONE / 2 + 2) * u, planche.center().y())
    painter.save()
    painter.translate(centre)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.fillPath(
        silhouette_maison(6.6 * u).translated(0, 0.9),
        avec_alpha(images.lumiere.toile("#FFE9C4"), 150),
    )
    painter.fillPath(silhouette_maison(6.6 * u), images.lumiere.toile("#A33B2E"))
    painter.restore()
    if reste > 24 * u:
        fonte = _police(12.5 * u)
        zone = planche.adjusted((LARGEUR_ICONE + 5) * u, 0, -9 * u, 0)
        texte = QFontMetricsF(fonte).elidedText(
            texte, Qt.TextElideMode.ElideRight, zone.width() + 1
        )
        _graver(
            painter,
            zone,
            texte,
            fonte,
            images,
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
        )
    return planche
