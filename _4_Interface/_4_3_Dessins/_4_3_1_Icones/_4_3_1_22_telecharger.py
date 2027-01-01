################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_1_Icones                                      #
# 4.3.1.22 – Script de création de l'icône d'export / import                   #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QBrush,
    QColor,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPainterPathStroker,
    QPen,
    QRadialGradient,
)

from _0_Utilitaires._0_3_fonctions_utiles_pyqt6 import _dessiner_badge_validation

# Carnet : haut et bas de la couverture, puis tranche
COULEURS_EXPORT = ("#6FD0C6", "#2B9C97", "#1E7673")
COULEURS_IMPORT = ("#A99BE8", "#6C5BC4", "#4B3E98")

COULEURS_FLECHE = ("#FFC56B", "#F0872F")
COULEUR_PAGES = "#F7F9FD"
COULEUR_TRAIT_PAGES = "#C3CCE0"
COULEUR_DORURE = "#FFF3CF"


# 1 -- Éléments de l'icône -----------------------------------------------------


## 1.1 -- Flèche ---------------------------------------------------------------


def _chemin_fleche(queue: QPointF, longueur: float, epaisseur: float) -> QPainterPath:
    """Flèche horizontale qui pointe vers la droite, aux angles arrondis."""

    x, y = queue.x(), queue.y()
    demi_pointe = epaisseur * 1.45
    x_pointe = x + longueur
    x_fin_tige = x_pointe - demi_pointe * 1.05

    chemin = QPainterPath(QPointF(x, y - epaisseur / 2))
    chemin.lineTo(x_fin_tige, y - epaisseur / 2)
    chemin.lineTo(x_fin_tige, y - demi_pointe)
    chemin.lineTo(x_pointe, y)
    chemin.lineTo(x_fin_tige, y + demi_pointe)
    chemin.lineTo(x_fin_tige, y + epaisseur / 2)
    chemin.lineTo(x, y + epaisseur / 2)
    chemin.closeSubpath()

    return _epaissir(chemin, epaisseur * 0.27)


def _epaissir(chemin: QPainterPath, marge: float) -> QPainterPath:
    """Agrandit une forme tout autour, en arrondissant ses angles."""

    contour = QPainterPathStroker()
    contour.setWidth(marge)
    contour.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    return chemin.united(contour.createStroke(chemin))


## 1.2 -- Carnet de voyage -----------------------------------------------------


def _dessiner_carnet(
    painter: QPainter, taille: float, couleurs: tuple[str, str, str]
) -> None:
    """Carnet relié, centré sur l'origine : couverture avec un globe doré,
    dos plus foncé à gauche et pages qui dépassent en bas."""

    clair, fonce, tranche = couleurs
    largeur, hauteur = taille * 0.60, taille * 0.82
    gauche, haut = -largeur / 2, -hauteur / 2
    rayon = taille * 0.07

    # Dos de la couverture, puis pages
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(tranche))
    painter.drawRoundedRect(
        QRectF(gauche, haut + taille * 0.03, largeur, hauteur), rayon, rayon
    )
    painter.setBrush(QColor(COULEUR_PAGES))
    painter.drawRoundedRect(
        QRectF(
            gauche + taille * 0.04,
            haut + taille * 0.03,
            largeur - taille * 0.065,
            hauteur - taille * 0.03,
        ),
        taille * 0.04,
        taille * 0.04,
    )
    y_trait = -haut - taille * 0.018
    painter.setPen(QPen(QColor(COULEUR_TRAIT_PAGES), taille * 0.012))
    painter.drawLine(
        QPointF(gauche + taille * 0.08, y_trait),
        QPointF(-gauche - taille * 0.05, y_trait),
    )

    # Couverture
    couverture = QPainterPath()
    couverture.addRoundedRect(
        QRectF(gauche, haut, largeur, hauteur - taille * 0.045), rayon, rayon
    )
    degrade = QLinearGradient(QPointF(gauche, haut), QPointF(-gauche, -haut))
    degrade.setColorAt(0.0, QColor(clair))
    degrade.setColorAt(1.0, QColor(fonce))
    painter.fillPath(couverture, QBrush(degrade))

    # Reliure
    bande = QPainterPath()
    bande.addRect(QRectF(gauche, haut, taille * 0.10, hauteur))
    couleur_reliure = QColor(tranche)
    couleur_reliure.setAlphaF(0.55)
    painter.fillPath(couverture.intersected(bande), couleur_reliure)

    # Globe doré
    globe, rayon_globe = QPointF(taille * 0.05, -taille * 0.13), taille * 0.145
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(QPen(QColor(COULEUR_DORURE), taille * 0.026))
    painter.drawEllipse(globe, rayon_globe, rayon_globe)
    painter.drawEllipse(globe, rayon_globe * 0.42, rayon_globe)
    painter.drawLine(
        QPointF(globe.x() - rayon_globe, globe.y()),
        QPointF(globe.x() + rayon_globe, globe.y()),
    )


# 2 -- Fonction de création de l'icône -----------------------------------------


def _dessiner_icone_telechargement(
    painter: QPainter,
    centre: QPointF,
    taille: float,
    validee: bool,
    export: bool = True,
) -> None:
    """Icône d'export ou d'import des voyages : un carnet de voyage et une
    flèche.

    À l'export, la flèche sort du carnet (turquoise, à gauche) ; à l'import,
    elle y entre (violet, à droite). Un vide sépare la flèche du carnet : il
    laisse voir le fond, et l'icône convient donc aux thèmes clair et sombre.
    Une fois l'action réussie (`validee`), la coche verte remplace la flèche."""

    cote = -1 if export else 1

    painter.save()
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.translate(centre)

    # Ombre portée
    painter.save()
    painter.translate(cote * taille * 0.10, taille * 0.45)
    painter.scale(1.0, 0.16)
    ombre = QRadialGradient(QPointF(0, 0), taille * 0.36)
    ombre.setColorAt(0.0, QColor(40, 50, 80, 70))
    ombre.setColorAt(1.0, QColor(40, 50, 80, 0))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QBrush(ombre))
    painter.drawEllipse(QPointF(0, 0), taille * 0.36, taille * 0.36)
    painter.restore()

    epaisseur = taille * 0.15
    queue = QPointF(taille * (-0.02 if export else -0.46), taille * 0.20)
    fleche = _chemin_fleche(queue=queue, longueur=taille * 0.47, epaisseur=epaisseur)

    # Carnet légèrement penché, évidé autour de la flèche
    visible = QPainterPath()
    visible.addRect(QRectF(-taille, -taille, 2 * taille, 2 * taille))
    painter.save()
    if not validee:
        painter.setClipPath(visible.subtracted(_epaissir(fleche, taille * 0.065)))
    painter.translate(cote * taille * 0.13, -taille * 0.01)
    painter.rotate(cote * 5)
    _dessiner_carnet(
        painter=painter,
        taille=taille,
        couleurs=COULEURS_EXPORT if export else COULEURS_IMPORT,
    )
    painter.restore()

    # Coche à la place de la flèche
    if validee:
        painter.restore()
        _dessiner_badge_validation(painter=painter, centre=centre, taille=taille)
        return

    # Flèche
    degrade = QLinearGradient(
        QPointF(0, queue.y() - epaisseur * 1.5), QPointF(0, queue.y() + epaisseur * 1.5)
    )
    degrade.setColorAt(0.0, QColor(COULEURS_FLECHE[0]))
    degrade.setColorAt(1.0, QColor(COULEURS_FLECHE[1]))
    painter.fillPath(fleche, QBrush(degrade))

    painter.restore()
