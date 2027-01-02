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
    """Marmite fumante : Europe de l'Est."""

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
    """Poisson : pays nordiques, côtes et grands lacs."""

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


def dessiner_pates(painter: QPainter) -> None:
    """Assiette de spaghettis à la tomate : Italie."""

    disque(painter, "#8FB0C9", 12, 15.6, 11, 5.8)
    disque(painter, "#F4F8FB", 12, 14.8, 11, 5.6)

    # Nid de pâtes, puis ses fils
    disque(painter, "#F2C65A", 12, 12, 7.6, 5.4)
    for largeur, hauteur in ((6, 3.9), (3.9, 2.4)):
        for depart in (200, 20):
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(crayon("#CF922A", 1))
            painter.drawArc(
                QRectF(12 - largeur, 12.6 - hauteur, 2 * largeur, 2 * hauteur),
                depart * 16,
                140 * 16,
            )

    disque(painter, "#D23F2E", 12, 8.4, 4.6, 2.9)
    disque(painter, "#F0786A", 10.4, 7.6, 1.3, 0.8)
    feuille = contour((12, 7.4), (12.6, 3.4, 17.4, 2.4), (18, 6.6, 12, 7.4))
    painter.fillPath(feuille, QColor("#4E9A4B"))


def dessiner_crepe(painter: QPainter) -> None:
    """Pile de crêpes et son beurre : Bretagne, Russie et Inde du Sud."""

    disque(painter, "#8FB0C9", 12, 19, 11, 3.6)
    disque(painter, "#F4F8FB", 12, 18.2, 11, 3.5)
    for x, y in ((12.4, 17), (11.5, 14.4), (12.5, 11.8), (12, 9.2)):
        disque(painter, "#B9722C", x, y + 1.1, 9, 3.9)
        disque(painter, "#F3CD7E", x, y, 9, 3.9)
    disque(painter, "#DDA04A", 12, 9.1, 6.8, 2.7)
    facette(painter, "#FFF6C2", (8.6, 7.6), (12.4, 5.8), (15.8, 7.4), (12, 9.4))
    facette(painter, "#F2D45C", (8.6, 7.6), (12, 9.4), (12, 11), (8.6, 9.2))
    facette(painter, "#DDB83E", (12, 9.4), (15.8, 7.4), (15.8, 9), (12, 11))


def dessiner_frites(painter: QPainter) -> None:
    """Cornet de frites : Belgique, nord de la France et Québec."""

    for x, sommet, penche in (
        (5.4, 5.6, -1.6),
        (8.8, 2.6, -0.8),
        (12.2, 4.2, 0),
        (15.4, 2, 0.8),
        (18.6, 5.2, 1.6),
    ):
        pied = 12 + (x - 12) * 0.8
        trait(painter, "#E0A024", 3.1, (pied, 14), (x + penche, sommet))
        trait(painter, "#FFD35A", 1.9, (pied - 0.3, 14), (x + penche - 0.3, sommet))

    cornet = contour((3.4, 10.6), (12, 14.6, 20.6, 10.6), (18, 22.4), (6, 22.4))
    painter.fillPath(cornet, QColor("#D2402F"))
    facette(painter, "#FFF1E6", (10.6, 12.6), (13.4, 12.6), (13, 22.4), (11, 22.4))


def dessiner_pomme_de_terre(painter: QPainter) -> None:
    """Pommes de terre : Andes, Irlande et plaine du nord de l'Europe."""

    arriere = courbe([(9, 7), (14, 2.6), (20.4, 4.6), (21.6, 10.6), (15, 13)], True)
    painter.fillPath(arriere, QColor("#A9763E"))
    avant = [(2, 15.4), (5.4, 9.8), (12, 8.6), (18.6, 11.4), (20, 17.4), (13.4, 21.8)]
    painter.fillPath(courbe([*avant, (5.4, 20.8)], True), QColor("#D3A05E"))
    disque(painter, "#EBC78D", 8, 12.6, 2.4, 1.4)
    for x, y in ((13.6, 12.6), (9, 17.6), (15.6, 17)):
        disque(painter, "#8F602F", x, y, 1.1, 0.7)
    for x, y in ((15.6, 5.8), (18.8, 8)):
        disque(painter, "#7D5226", x, y, 0.9, 0.6)


# 2 -- Amériques ---------------------------------------------------------------


def dessiner_hamburger(painter: QPainter) -> None:
    """Hamburger : États-Unis et Canada."""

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


def dessiner_plantain(painter: QPainter) -> None:
    """Bananes plantains : tropiques d'Amérique et Afrique des Grands Lacs."""

    for couleur, reflet, recul in (
        ("#7FA63A", "#A9C95F", 4.6),
        ("#F0C534", "#FFE58A", 0),
    ):
        painter.save()
        painter.translate(recul * 0.5 - 1.2, -recul)
        fruit = contour(
            (3, 9), (4.4, 21, 15.6, 23.4, 21.4, 16.2), (13.6, 18, 8, 15, 5.8, 8.4)
        )
        painter.fillPath(fruit, QColor(couleur))
        arete = contour((5.2, 12.6), (8.6, 18.6, 16, 19), ferme=False)
        painter.strokePath(arete, crayon(reflet, 1.3))
        trait(painter, "#6B4A22", 2, (4.2, 8.8), (4.4, 7.2))
        disque(painter, "#6B4A22", 21, 16.5, 0.9)
        painter.restore()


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


def dessiner_datte(painter: QPainter) -> None:
    """Régime de dattes : oasis du Sahara et de l'Arabie."""

    tige = contour((12, 1.4), (12.6, 5, 12, 9), ferme=False)
    painter.strokePath(tige, crayon("#D59A2E", 2))
    for x, y, angle in (
        (5.2, 9.4, 32),
        (18.8, 9.4, -32),
        (12, 11.2, 0),
        (7.6, 17, 16),
        (16.4, 17, -16),
    ):
        trait(painter, "#D59A2E", 1.2, (12.2, 4.6), (x, y - 3))
        painter.save()
        painter.translate(x, y)
        painter.rotate(angle)
        disque(painter, "#7A3B1D", 0, 0, 3, 4.7)
        disque(painter, "#B8693A", -0.9, -0.8, 0.9, 2.3)
        painter.restore()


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
    """Crevette : Asie du Sud-Est et côtes tropicales."""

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
    """Noix de coco : îles et côtes tropicales."""

    disque(painter, "#7A4B2A", 12, 13.6, 9.8, 8.6)
    disque(painter, "#FFFDF6", 12, 11.2, 8.4, 5.2)
    disque(painter, "#BFE3E6", 12, 11.8, 6, 3.4)
    trait(painter, "#A6754B", 1.1, (6.6, 18.4), (9.4, 20))
    trait(painter, "#E5533D", 1.7, (12.8, 12), (17, 1.8), (20.6, 2.6))


def dessiner_riz(painter: QPainter) -> None:
    """Grand plat de riz garni : paella, plov, biryani et riz au gras."""

    for cote in (-1, 1):
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(crayon("#5B6670", 1.7))
        painter.drawArc(QRectF(12 + cote * 9.1 - 2, 10.2, 4, 5), 0, 360 * 16)
    disque(painter, "#5B6670", 12, 13.6, 10.2, 8)
    disque(painter, "#F7BE3C", 12, 12.6, 8.8, 6.4)
    for x, y in (
        (6, 11.6),
        (8.6, 15.6),
        (11.4, 9),
        (12.4, 13),
        (15, 16.6),
        (18, 13.4),
        (15.8, 8.8),
    ):
        trait(painter, "#FFF0BE", 1.2, (x - 0.5, y + 0.3), (x + 0.6, y - 0.3))
    for x, y, couleur in (
        (8.2, 9, "#D9442F"),
        (16.6, 11.2, "#D9442F"),
        (11.4, 16.4, "#D9442F"),
        (8.4, 12.8, "#5E9A45"),
        (13.8, 10.4, "#5E9A45"),
        (17.4, 15.4, "#5E9A45"),
    ):
        disque(painter, couleur, x, y, 1.3, 1)


def dessiner_ravioli(painter: QPainter) -> None:
    """Ravioli à la vapeur : de la Pologne à la Chine du Nord."""

    pate = contour(
        (1.6, 17.4), (2.6, 8, 12, 6.8), (21.4, 8, 22.4, 17.4), (12, 22.6, 1.6, 17.4)
    )
    painter.fillPath(pate, QColor("#F3DDB4"))
    ombre = contour((1.6, 17.4), (12, 22.6, 22.4, 17.4), (12, 19.2, 1.6, 17.4))
    painter.fillPath(ombre, QColor("#D1A869"))

    # Bord plissé
    for x, y in ((4.2, 11.8), (7.4, 8.6), (12, 7.2), (16.6, 8.6), (19.8, 11.8)):
        disque(painter, "#E3C38C", x, y, 2.5, 2.2)
        pli = contour((x, y), (12 + (x - 12) * 0.9, y + 2), ferme=False)
        painter.strokePath(pli, crayon("#B98B4B", 1.2))
    vapeur = contour((12, 4.2), (10.4, 3, 12, 1.2), ferme=False)
    painter.strokePath(vapeur, crayon("#A9BAC6", 1.4))


def dessiner_sushi(painter: QPainter) -> None:
    """Sushi au saumon : Japon."""

    bloc(painter, 2.6, 11.6, 21.4, 20.4, "#FFFFFF", 4)
    for x, y in ((6, 17.6), (9, 18.8), (15.4, 18.6), (18.4, 17.2)):
        disque(painter, "#D5DEE4", x, y, 1, 0.6)
    saumon = contour(
        (1.6, 13.4), (2.4, 5.4, 12, 5.2), (21.6, 5.4, 22.4, 13.4), (12, 10.4, 1.6, 13.4)
    )
    painter.fillPath(saumon, QColor("#F5834F"))
    for x in (6, 15.6):
        veine = contour((x, 10.8), (x + 0.4, 8, x + 2.2, 6.6), ferme=False)
        painter.strokePath(veine, crayon("#FFD0B3", 1.3))
    facette(painter, "#26352E", (10, 5.2), (14, 5.2), (14, 20.4), (10, 20.4))


CUISINES = {
    "olive": dessiner_olive,
    "fromage": dessiner_fromage,
    "bretzel": dessiner_bretzel,
    "marmite": dessiner_marmite,
    "poisson": dessiner_poisson,
    "théière": dessiner_theiere,
    "pâtes": dessiner_pates,
    "crêpe": dessiner_crepe,
    "frites": dessiner_frites,
    "pomme de terre": dessiner_pomme_de_terre,
    "hamburger": dessiner_hamburger,
    "grillade": dessiner_grillade,
    "maïs": dessiner_mais,
    "piment": dessiner_piment,
    "plantain": dessiner_plantain,
    "tajine": dessiner_tajine,
    "brochette": dessiner_brochette,
    "mortier": dessiner_mortier,
    "galette": dessiner_galette,
    "datte": dessiner_datte,
    "curry": dessiner_curry,
    "baguettes": dessiner_baguettes,
    "crevette": dessiner_crevette,
    "coco": dessiner_coco,
    "riz": dessiner_riz,
    "ravioli": dessiner_ravioli,
    "sushi": dessiner_sushi,
}
