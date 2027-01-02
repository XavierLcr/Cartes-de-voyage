################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_9_Traits                                      #
# 4.3.9.2 – Icônes des cuisines, dans un carré de 24 × 24                      #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math

from PyQt6.QtCore import QRectF, Qt
from PyQt6.QtGui import QColor, QPainter

from _4_Interface._4_3_Dessins._4_3_0_outils import (
    bloc,
    contour,
    courbe,
    crayon,
    disque,
    facette,
    trait,
)


# 1 -- Europe ------------------------------------------------------------------


def dessiner_olive(painter: QPainter) -> None:
    """Rameau d'olivier : Méditerranée."""

    branche = contour((3, 20), (12, 15, 20.5, 3.5), ferme=False)
    painter.strokePath(branche, crayon("#7C6A3A", 1.5))

    for x, y, angle in (
        (7.5, 12.5, -75),
        (14, 6.5, -80),
        (13, 17, 10),
        (19.5, 10.5, 0),
    ):
        painter.save()
        painter.translate(x, y)
        painter.rotate(angle)
        disque(painter, "#8DB35A", 0, 0, 4.6, 1.9)
        painter.restore()

    for x, y in ((9.2, 20), (16.5, 14.6)):
        disque(painter, "#5E7F2E", x, y, 3, 2.6)
        disque(painter, "#B7D383", x - 0.8, y - 0.9, 0.9, 0.7)


def dessiner_fromage(painter: QPainter) -> None:
    """Part de fromage : France, Suisse et Benelux."""

    facette(painter, "#FFE28C", (1.8, 13), (16, 4.5), (22.2, 11.8))
    facette(painter, "#F3BA36", (1.8, 13), (22.2, 11.8), (22.2, 19.6), (1.8, 20))
    for x, y, rayon in ((7.5, 16.6, 1.9), (13.6, 17.6, 1.2), (17.8, 15.3, 1.7)):
        disque(painter, "#D0871B", x, y, rayon)
    disque(painter, "#EEC25A", 14.5, 9.3, 1.7, 1)


def dessiner_bretzel(painter: QPainter) -> None:
    """Bretzel : pays de langue allemande et leurs voisins."""

    droite = ((12, 12.4), (14.8, 7.4), (18, 4.8), (21.6, 8.8), (18.4, 16.6))
    gauche = [(24 - x, y) for x, y in reversed(droite)]
    pate = courbe([(7.4, 18.2), *droite, (12, 20.4), *gauche, (16.6, 18.2)])
    painter.strokePath(pate, crayon("#8E4A1C", 3.7))
    painter.strokePath(pate, crayon("#C9762F", 2.5))
    for x, y in ((4.3, 13.5), (19.6, 13.8), (12, 20.2), (17.6, 5.2), (6.2, 5.3)):
        disque(painter, "#FFF6E4", x, y, 0.65)


def dessiner_marmite(painter: QPainter) -> None:
    """Marmite fumante : Europe de l'Est et steppes."""

    for x in (9, 15):
        vapeur = contour(
            (x, 7.2), (x - 2, 5.4, x, 4), (x + 1.8, 2.8, x, 1.4), ferme=False
        )
        painter.strokePath(vapeur, crayon("#A9BAC6", 1.4))

    trait(painter, "#8D2F28", 2, (2.2, 13.6), (21.8, 13.6))
    bloc(painter, 4.2, 10.5, 19.8, 21.6, "#C8453B", 3.6)
    bloc(painter, 3.2, 9, 20.8, 11.8, "#E5766B", 1.3)
    trait(painter, "#E9988F", 1.4, (7, 14.6), (7, 17.6))


def dessiner_poisson(painter: QPainter) -> None:
    """Poisson : pays nordiques."""

    corps = contour((1.5, 12), (8, 3.5, 17, 12), (8, 20.5, 1.5, 12))
    painter.fillPath(corps, QColor("#5FA9CF"))
    facette(painter, "#3F86AE", (15, 12), (22.5, 6), (21, 12), (22.5, 18))
    disque(painter, "#173747", 6, 11, 1.2)
    ouie = contour((9.3, 8.3), (11, 12, 9.3, 15.7), ferme=False)
    painter.strokePath(ouie, crayon("#CDE9F6", 1.2))


def dessiner_theiere(painter: QPainter) -> None:
    """Théière : îles Britanniques."""

    anse = contour((16.5, 11), (23, 9.5, 23, 18, 16.5, 17.6), ferme=False)
    painter.strokePath(anse, crayon("#35709B", 1.8))
    bec = contour((6.5, 12), (4.4, 11.6, 3.4, 8), (0.9, 8.6), (2, 15.6, 7, 17.6))
    painter.fillPath(bec, QColor("#35709B"))
    disque(painter, "#4F92C2", 11.8, 14.8, 7, 6)
    bloc(painter, 8.2, 20, 15.4, 21.8, "#35709B", 0.8)
    painter.fillPath(contour((7, 9.6), (11.8, 4.6, 16.6, 9.6)), QColor("#7DB4DA"))
    disque(painter, "#F2C14E", 11.8, 6, 1.5)
    trait(painter, "#DCEDF8", 1.3, (7.6, 13.2), (7.4, 15.6))


# 2 -- Amériques ---------------------------------------------------------------


def dessiner_hamburger(painter: QPainter) -> None:
    """Hamburger : Amérique du Nord."""

    pain = contour((2.5, 10.6), (3, 3, 12, 3), (21, 3, 21.5, 10.6))
    painter.fillPath(pain, QColor("#E3A24B"))
    for x, y in ((8, 6.6), (12.2, 5.2), (16, 7)):
        disque(painter, "#FFF0CC", x, y, 0.95, 0.6)
    bloc(painter, 1.8, 10.8, 22.2, 13.2, "#7FB84B", 1.2)
    facette(painter, "#FFC93C", (3.4, 13), (20.6, 13), (16, 16.2))
    bloc(painter, 2.6, 13.8, 21.4, 17, "#7A4526", 1.5)
    facette(painter, "#FFC93C", (5.6, 13.6), (15.4, 13.6), (10.5, 16))
    bloc(painter, 3, 17.6, 21, 21.4, "#D38E3A", 1.9)


def dessiner_grillade(painter: QPainter) -> None:
    """Pièce de bœuf grillée : Amérique australe, Australie et Afrique australe."""

    bords = [(2.4, 12.5), (6, 5.4), (13.5, 3.4), (20.6, 6.4), (21.4, 13)]
    bords += [(16.5, 16.8), (12, 20.6), (5.6, 19)]
    viande = courbe(bords, fermee=True)
    painter.fillPath(viande, QColor("#B2493B"))
    painter.strokePath(viande, crayon("#F2D3BC", 1.9))

    for x in (6.6, 10.4, 14.2):
        trait(painter, "#6E241D", 1.5, (x, 15.6), (x + 4.2, 7.6))
    disque(painter, "#FFF4E8", 17.6, 9.6, 1.9)
    disque(painter, "#D9A98C", 17.6, 9.6, 0.8)


def dessiner_mais(painter: QPainter) -> None:
    """Épi de maïs : du Mexique aux Andes."""

    painter.save()
    painter.translate(12, 12)
    painter.rotate(35)
    epi = contour(
        (0, -11), (5.6, -9, 4.8, 3, 3.6, 7), (-3.6, 7), (-4.8, 3, -5.6, -9, 0, -11)
    )
    painter.fillPath(epi, QColor("#FFCE3D"))

    # Grains en lignes, plus serrés vers la pointe
    for y in range(-8, 6, 2):
        largeur = 2.9 if y > -7 else 1.5
        for x in (-largeur, 0, largeur):
            disque(painter, "#E59F1C", x, y, 0.75)

    for cote in (-1, 1):
        feuille = contour(
            (0, 11),
            (cote * 7.4, 8, cote * 6.4, 0, cote * 5.4, -4.5),
            (cote * 3, 3, 0, 7),
        )
        painter.fillPath(feuille, QColor("#5FA552" if cote < 0 else "#4A8F43"))
    painter.restore()


def dessiner_piment(painter: QPainter) -> None:
    """Piment : Antilles, Guyanes et îles créoles de l'océan Indien."""

    fruit = contour(
        (14.6, 6.4), (22.6, 7.6, 20.4, 18.6, 3, 21), (11, 16.4, 10.6, 11.4, 10.2, 8.4)
    )
    painter.fillPath(fruit, QColor("#DB3B30"))
    reflet = contour((16.6, 9.4), (17, 13.6, 12.4, 16.6), ferme=False)
    painter.strokePath(reflet, crayon("#F58D7D", 1.4))
    calice = contour(
        (8.8, 8.8), (9.8, 4, 14.4, 4.4), (18.2, 5, 17.8, 8), (13, 6.8, 8.8, 8.8)
    )
    painter.fillPath(calice, QColor("#4E9A4B"))
    queue = contour((13.6, 5), (13.4, 2.4, 16, 1.6), ferme=False)
    painter.strokePath(queue, crayon("#4E9A4B", 2))


# 3 -- Afrique et Moyen-Orient -------------------------------------------------


def dessiner_tajine(painter: QPainter) -> None:
    """Tajine : Maghreb."""

    cloche = contour((4, 15.5), (10.5, 13, 11, 5), (13, 5), (13.5, 13, 20, 15.5))
    painter.fillPath(cloche, QColor("#C7643A"))
    disque(painter, "#E58A55", 12, 4, 2.1, 1.9)
    frise = contour((7.3, 13.6), (12, 11.6, 16.7, 13.6), ferme=False)
    painter.strokePath(frise, crayon("#F4C27A", 1.2))
    plat = contour(
        (2, 16.5), (22, 16.5), (20.5, 21.5, 16, 21.5), (8, 21.5), (3.5, 21.5, 2, 16.5)
    )
    painter.fillPath(plat, QColor("#8E3F23"))


def dessiner_brochette(painter: QPainter) -> None:
    """Brochette : Moyen-Orient, Balkans, Caucase et Asie centrale."""

    painter.save()
    painter.translate(12, 12)
    painter.rotate(-45)
    trait(painter, "#9AA3AB", 1.5, (-13.5, 0), (13.5, 0))
    for x, largeur, hauteur, couleur in (
        (-8.6, 4.8, 8.4, "#9C5630"),
        (-3.4, 2.4, 7.4, "#6FAE4C"),
        (-0.6, 4.8, 8.4, "#9C5630"),
        (4.6, 3.8, 7.6, "#D9442F"),
    ):
        bloc(painter, x, -hauteur / 2, x + largeur, hauteur / 2, couleur, 1.4)
        trait(painter, QColor(255, 255, 255, 70), 0.9, (x + 1, -1.8), (x + 1, 1.2))
    painter.restore()


def dessiner_mortier(painter: QPainter) -> None:
    """Mortier et pilon : Afrique de l'Ouest, centrale et de l'Est."""

    trait(painter, "#D8A465", 3.2, (11.5, 11), (18.6, 2.6))
    cuve = contour(
        (3.4, 9.6),
        (20.6, 9.6),
        (20, 16.6, 14.6, 18.2),
        (9.4, 18.2),
        (4, 16.6, 3.4, 9.6),
    )
    painter.fillPath(cuve, QColor("#A0673A"))
    bloc(painter, 2.6, 8.6, 21.4, 11.4, "#BD8350", 1.3)
    facette(painter, "#7F4E2A", (9.6, 17.8), (14.4, 17.8), (17.4, 22), (6.6, 22))
    trait(
        painter,
        "#E7BE8C",
        1,
        (6.4, 13.8),
        (9, 15.4),
        (12, 13.8),
        (15, 15.4),
        (17.6, 13.8),
    )


def dessiner_galette(painter: QPainter) -> None:
    """Grande galette garnie : Corne de l'Afrique et Soudan."""

    disque(painter, "#A87B4F", 12, 12, 10.8)
    disque(painter, "#EBD2A8", 12, 12, 9.2)
    for x, y, couleur in (
        (8.4, 8.4, "#C4452F"),
        (15.6, 8.4, "#F0B02A"),
        (8.4, 15.6, "#5E9A45"),
        (15.6, 15.6, "#8B4A2B"),
    ):
        disque(painter, couleur, x, y, 2.9)
    disque(painter, "#FFFBF0", 12, 12, 1.9)


# 4 -- Asie et Océanie ---------------------------------------------------------


def dessiner_curry(painter: QPainter) -> None:
    """Plat de curry : Asie du Sud."""

    bol = contour(
        (2.6, 11), (21.4, 11), (20.6, 18.8, 15, 20.6), (9, 20.6), (3.4, 18.8, 2.6, 11)
    )
    painter.fillPath(bol, QColor("#B77A3C"))
    disque(painter, "#D9A05C", 12, 10.8, 10.4, 4.4)
    disque(painter, "#EE7F1F", 12, 10.8, 8.9, 3.3)
    for x, y in ((7.6, 10.6), (13.4, 12), (16.6, 10)):
        disque(painter, "#FFC65C", x, y, 1.5, 0.9)
    for angle in (-30, 35):
        painter.save()
        painter.translate(11.4, 9.6)
        painter.rotate(angle)
        disque(painter, "#4E9A4B", 1.5, 0, 1.9, 0.9)
        painter.restore()
    bloc(painter, 8, 20, 16, 22, "#93602C", 0.9)


def dessiner_baguettes(painter: QPainter) -> None:
    """Bol de riz et baguettes : Asie de l'Est."""

    trait(painter, "#B97A45", 1.6, (13.5, 10), (21.5, 1.5))
    trait(painter, "#B97A45", 1.6, (10.5, 10), (17.5, 1.5))
    riz = contour((4, 11.5), (6, 6.5, 12, 7), (18, 6.5, 20, 11.5))
    painter.fillPath(riz, QColor("#FFFFFF"))
    bol = contour(
        (2, 11.5), (22, 11.5), (21.5, 18.5, 16, 20), (8, 20), (2.5, 18.5, 2, 11.5)
    )
    painter.fillPath(bol, QColor("#C5433B"))
    bloc(painter, 8, 19.5, 16, 21.9, "#9C2F2B", 1)


def dessiner_crevette(painter: QPainter) -> None:
    """Crevette : Asie du Sud-Est."""

    corps = QRectF(5.2, 5.6, 12.4, 12.4)
    for decalage in (0, 1.6):
        antenne = contour(
            (16, 6.6), (21, 3 + decalage, 22.6, 8 + 2 * decalage), ferme=False
        )
        painter.strokePath(antenne, crayon("#C24B2C", 0.9))
    facette(painter, "#D9532F", (13, 17.2), (20.4, 14.6), (18.6, 18.4), (20.2, 22.2))

    # Corps en arc, de la tête en haut à droite jusqu'à la queue en bas
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(crayon("#F4805A", 5.6))
    painter.drawArc(corps, 45 * 16, 225 * 16)

    for degres in (95, 130, 165, 200, 235):
        cos, sin = math.cos(math.radians(degres)), -math.sin(math.radians(degres))
        bouts = ((11.4 + cos * r, 11.8 + sin * r) for r in (4, 8.4))
        trait(painter, "#FFC3A6", 1, *bouts)
    disque(painter, "#2B2320", 15.6, 7, 1)


def dessiner_coco(painter: QPainter) -> None:
    """Noix de coco : îles du Pacifique."""

    disque(painter, "#7A4B2A", 12, 13.6, 9.8, 8.6)
    disque(painter, "#FFFDF6", 12, 11.2, 8.4, 5.2)
    disque(painter, "#BFE3E6", 12, 11.8, 6, 3.4)
    trait(painter, "#A6754B", 1.1, (6.6, 18.4), (9.4, 20))
    trait(painter, "#E5533D", 1.7, (12.8, 12), (17, 1.8), (20.6, 2.6))


CUISINES = {
    "olive": dessiner_olive,
    "fromage": dessiner_fromage,
    "bretzel": dessiner_bretzel,
    "marmite": dessiner_marmite,
    "poisson": dessiner_poisson,
    "théière": dessiner_theiere,
    "hamburger": dessiner_hamburger,
    "grillade": dessiner_grillade,
    "maïs": dessiner_mais,
    "piment": dessiner_piment,
    "tajine": dessiner_tajine,
    "brochette": dessiner_brochette,
    "mortier": dessiner_mortier,
    "galette": dessiner_galette,
    "curry": dessiner_curry,
    "baguettes": dessiner_baguettes,
    "crevette": dessiner_crevette,
    "coco": dessiner_coco,
}
