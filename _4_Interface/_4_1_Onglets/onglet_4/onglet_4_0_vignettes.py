################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/                                          #
# 4.0 – Vignettes du menu : le décor de chaque page, en miniature              #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QColor,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
    QPolygonF,
    QRadialGradient,
)

from _0_Utilitaires._0_2_fonctions_graphiques import COULEURS_CONTINENTS
from _4_Interface._4_3_Dessins._4_3_4_Transports._4_3_4_6_montgolfiere import (
    Montgolfiere,
)
from _4_Interface._4_3_Dessins._4_3_4_Transports._4_3_4_8_cerf_volant import (
    dessiner_cerf_volant,
    dessiner_queue,
)
from _4_Interface._4_3_Dessins._4_3_4_Transports._4_3_4_9_ballon import dessiner_ballon

# Taille dans laquelle les décors sont dessinés. Les bords gauche et droit peuvent
# être un peu rognés : le sujet reste donc au milieu.
LARGEUR, HAUTEUR = 116, 100
SCENE = QRectF(0, 0, LARGEUR, HAUTEUR)

# Laiton et dorures, du reflet à l'ombre
OR = ("#F7DF9A", "#D9A941", "#9A6B1E")


# 1 -- Outils ------------------------------------------------------------------


def degrade(zone: QRectF, *couleurs: str, horizontal: bool = False) -> QLinearGradient:
    """Dégradé régulier sur la zone, du haut vers le bas ou de gauche à droite."""

    fin = zone.topRight() if horizontal else zone.bottomLeft()
    resultat = QLinearGradient(zone.topLeft(), fin)
    for i, couleur in enumerate(couleurs):
        resultat.setColorAt(i / (len(couleurs) - 1), QColor(couleur))
    return resultat


def remplir(painter: QPainter, forme, couleur):
    """Remplit une forme sans contour : rectangle, tracé ou liste de points."""

    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(couleur) if isinstance(couleur, str) else couleur)
    if isinstance(forme, QRectF):
        painter.drawRect(forme)
    elif isinstance(forme, QPainterPath):
        painter.drawPath(forme)
    else:
        painter.drawPolygon(QPolygonF([QPointF(x, y) for x, y in forme]))


def disque(painter: QPainter, x: float, y: float, rayon: float, couleur):
    """Dessine un disque plein."""

    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(couleur) if isinstance(couleur, str) else couleur)
    painter.drawEllipse(QPointF(x, y), rayon, rayon)


def trait(painter: QPainter, couleur: str, epaisseur: float, *points):
    """Trace une ligne brisée aux bouts arrondis."""

    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(
        QPen(
            QColor(couleur),
            epaisseur,
            Qt.PenStyle.SolidLine,
            Qt.PenCapStyle.RoundCap,
            Qt.PenJoinStyle.RoundJoin,
        )
    )
    painter.drawPolyline(QPolygonF([QPointF(x, y) for x, y in points]))


def courbe(depart: tuple, *etapes: tuple) -> QPainterPath:
    """Trace une forme fermée ; chaque étape a deux nombres, quatre ou six."""

    forme = QPainterPath(QPointF(*depart))
    for etape in etapes:
        {2: forme.lineTo, 4: forme.quadTo, 6: forme.cubicTo}[len(etape)](*etape)
    forme.closeSubpath()
    return forme


# 2 -- Tableau de bord : le voilier du port ------------------------------------


def vignette_tableau_de_bord(painter: QPainter):
    """Le voilier qui sort du port, sous le soleil."""

    remplir(painter, SCENE, degrade(SCENE, "#7FC0EC", "#D5EDFA", "#D5EDFA"))

    halo = QRadialGradient(QPointF(90, 22), 26)
    halo.setColorAt(0.3, QColor(255, 236, 170, 190))
    halo.setColorAt(1.0, QColor(255, 236, 170, 0))
    disque(painter, 90, 22, 26, halo)
    disque(painter, 90, 22, 10, "#FFD65C")

    nuage = QPainterPath()
    nuage.setFillRule(Qt.FillRule.WindingFill)
    for x, y, rayon in ((16, 26, 4.5), (24, 22, 7), (32, 25, 5.5)):
        nuage.addEllipse(QPointF(x, y), rayon, rayon)
    nuage.addRect(QRectF(16, 25, 16, 5.5))
    remplir(painter, nuage, "#FBFDFF")

    # -- Côte au loin, puis mer ------------------------------------------------
    cote = courbe((0, 62), (0, 55), (14, 49, 30, 55), (44, 60, 60, 62))
    remplir(painter, cote, "#7FA9A0")
    mer = QRectF(0, 61, LARGEUR, 39)
    remplir(painter, mer, degrade(mer, "#4C9FD6", "#1F5F9E"))

    # -- Voilier ---------------------------------------------------------------
    trait(painter, "#7A5230", 1.8, (57, 12), (57, 72))
    voile = courbe((60, 14), (84, 34, 85, 65), (60, 65))
    remplir(painter, voile, "#FFFFFF")
    ombre = courbe((60, 50), (74, 47, 90, 50), (90, 65), (60, 65))
    remplir(painter, voile.intersected(ombre), "#E0E9F5")
    remplir(painter, courbe((54, 18), (42, 42, 32, 65), (54, 65)), "#E0556A")
    coque = courbe((29, 70), (92, 70), (88, 83, 78, 85), (42, 85), (33, 82, 29, 70))
    remplir(painter, coque, "#23457F")
    remplir(painter, [(29, 70), (92, 70), (91, 73.5), (30, 73.5)], "#F4F7FC")

    # -- Vagues, devant la coque -----------------------------------------------
    for y, couleur in ((86, "#2F76B6"), (94, "#1C568F")):
        vague = QPainterPath(QPointF(-4, y))
        for i in range(8):
            vague.quadTo(-4 + 16 * i + 8, y - 6, 12 + 16 * i, y)
        vague.lineTo(124, 101)
        vague.lineTo(-4, 101)
        remplir(painter, vague, couleur)


# 3 -- Continents : la carte marine de la passerelle ---------------------------

# Contours très simplifiés : longitude et latitude de chaque point
CONTOURS = {
    "North America": (
        "-166 66,-125 71,-95 73,-62 80,-22 82,-28 68,-46 60,-62 60,-54 48,-70 42,"
        "-81 26,-97 26,-95 17,-83 8,-105 20,-124 40,-132 56,-160 58"
    ),
    "South America": (
        "-78 9,-60 9,-35 -6,-40 -22,-56 -36,-68 -54,-75 -48,-71 -20,-81 -5"
    ),
    "Africa": (
        "-16 28,-6 36,11 37,32 31,43 11,51 11,40 -8,34 -26,19 -35,12 -14,8 4,-8 5"
    ),
    "Europe": (
        "-10 37,-2 44,-10 52,-4 59,8 58,14 69,30 71,58 68,58 52,40 46,26 38,14 40"
    ),
    "Asia": (
        "58 68,100 77,140 73,178 68,162 58,142 54,130 42,121 30,108 18,104 2,98 14,"
        "88 22,78 8,68 24,56 24,46 13,35 30,28 38,40 46,58 52"
    ),
    "Oceania": "114 -23,130 -12,142 -11,153 -27,147 -38,132 -32,116 -35",
}


def vignette_continents(painter: QPainter):
    """La carte marine dans son cadre de laiton, et trois cadrans."""

    remplir(painter, SCENE, degrade(SCENE, "#2B8198", "#124B5C"))

    cadre = QRectF(11, 9, 94, 59)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(0, 20, 30, 70))
    painter.drawRoundedRect(cadre.translated(0, 2), 5, 5)
    painter.setBrush(degrade(cadre, *OR))
    painter.drawRoundedRect(cadre, 5, 5)
    carte = cadre.adjusted(4, 4, -4, -4)
    remplir(painter, carte, degrade(carte, "#CDE5F1", "#A5CCE0"))

    trait(painter, "#8FB9CF", 0.6, (carte.left(), 45), (carte.right(), 45))
    for x in (34, 58, 82):
        trait(painter, "#8FB9CF", 0.6, (x, carte.top()), (x, carte.bottom()))

    painter.save()
    painter.setClipRect(carte, Qt.ClipOperation.IntersectClip)
    for continent, contour in CONTOURS.items():
        points = [tuple(map(float, point.split())) for point in contour.split(",")]
        couleur = QColor(COULEURS_CONTINENTS[continent])
        painter.setBrush(couleur)
        painter.setPen(QPen(couleur, 1.6, join=Qt.PenJoinStyle.RoundJoin))
        painter.drawPolygon(
            QPolygonF([QPointF(57 + 0.245 * x, 45 - 0.36 * y) for x, y in points])
        )
    painter.restore()

    for x, continent, part in (
        (33, "Africa", 90),
        (58, "Europe", 230),
        (83, "Asia", 140),
    ):
        disque(painter, x, 84, 10.5, degrade(QRectF(x, 73, 1, 21), *OR))
        disque(painter, x, 84, 8.2, "#FBF8EF")
        painter.setBrush(Qt.BrushStyle.NoBrush)
        pinceau = QPen(QColor(COULEURS_CONTINENTS[continent]), 2.6)
        pinceau.setCapStyle(Qt.PenCapStyle.FlatCap)
        painter.setPen(pinceau)
        painter.drawArc(QRectF(x - 5.8, 78.2, 11.6, 11.6), 90 * 16, -part * 16)


# 4 -- Classement : le podium de la salle d'honneur ----------------------------


def vignette_podium(painter: QPainter):
    """Les trois marches, sous les projecteurs, entre deux rideaux cramoisis."""

    remplir(painter, SCENE, degrade(SCENE, "#1B2C60", "#30488C"))

    lumiere = degrade(QRectF(0, 0, 1, 80), "#5AFFF1C8", "#00FFF1C8")
    for haut, bas in ((38, 24), (58, 58), (78, 92)):
        remplir(
            painter,
            [(haut - 3, 0), (haut + 3, 0), (bas + 15, 80), (bas - 15, 80)],
            lumiere,
        )

    sol = QRectF(0, 80, LARGEUR, 20)
    remplir(painter, sol, degrade(sol, "#A96F42", "#6F4224"))
    remplir(painter, [(43, 84), (73, 84), (82, 100), (34, 100)], "#B3243F")

    # -- Marches : argent, or et bronze ----------------------------------------
    for x, haut, couleurs in (
        (20, 55, ("#F2F5FA", "#C3CCDA", "#8E9AAE")),
        (72, 63, ("#F8D8C2", "#D99A73", "#A5633F")),
        (44, 41, ("#FDEBB0", "#EDBE4E", "#B98322")),
    ):
        fut = QRectF(x + 2, haut, 24, 86 - haut)
        remplir(painter, fut, degrade(fut, *couleurs))
        corniche = QRectF(x, haut - 3, 28, 5)
        remplir(painter, corniche, degrade(corniche, *couleurs[:2]))
        remplir(painter, QRectF(x, 84, 28, 3.5), couleurs[2])

    # -- Étoile, au-dessus de la première place --------------------------------
    etoile = []
    for i in range(10):
        rayon = 10.5 if i % 2 == 0 else 4.6
        angle = math.pi * i / 5
        etoile.append((58 + rayon * math.sin(angle), 23 - rayon * math.cos(angle)))
    remplir(painter, etoile, degrade(QRectF(47, 12, 22, 21), "#FFE9A0", "#E9AE34"))

    # -- Rideaux et frise dorée ------------------------------------------------
    for sens, bord in ((1, 0), (-1, LARGEUR)):
        rideau = courbe(
            (bord, 0),
            (bord + sens * 30, 0),
            (bord + sens * 27, 34, bord + sens * 11, 50),
            (bord + sens * 15, 76, bord + sens * 14, HAUTEUR),
            (bord, HAUTEUR),
        )
        remplir(painter, rideau, "#9E1F3C")
        for x_haut, x_bas in ((20, 8), (10, 4)):
            trait(
                painter,
                "#7A142C",
                1.6,
                (bord + sens * x_haut, 0),
                (bord + sens * x_bas, 48),
                (bord + sens * x_bas * 1.2, HAUTEUR),
            )
        trait(painter, OR[1], 2.6, (bord, 50), (bord + sens * 11, 50))
    frise = QRectF(0, 0, LARGEUR, 5)
    remplir(painter, frise, degrade(frise, *OR))


# 5 -- Suggestions : l'horloge du quai -----------------------------------------


def vignette_quai(painter: QPainter):
    """L'horloge sous la marquise, et le train à quai."""

    # -- Carrelage crème, puis soubassement vert -------------------------------
    remplir(painter, SCENE, "#F3EBD5")
    for i, y in enumerate((20, 32, 44, 56)):
        trait(painter, "#DACFB3", 0.9, (0, y), (LARGEUR, y))
        for x in range(-6 + 11 * (i % 2), LARGEUR + 1, 22):
            trait(painter, "#DACFB3", 0.9, (x, y), (x, y + 12))
    remplir(painter, QRectF(0, 66, LARGEUR, 34), "#2F6B59")
    remplir(painter, QRectF(0, 64, LARGEUR, 3), OR[1])

    # -- Train -----------------------------------------------------------------
    caisse = QRectF(-2, 71, 88, 20)
    remplir(painter, caisse, degrade(caisse, "#B23A4C", "#7E2032"))
    remplir(painter, QRectF(-2, 68, 90, 4.5), "#5C6470")
    for x in (6, 25, 44, 63):
        remplir(painter, QRectF(x, 75, 13, 8), "#FCE9B8")
    remplir(painter, QRectF(-2, 85.5, 88, 1.6), OR[1])
    remplir(painter, QRectF(0, 93, LARGEUR, 7), "#6E6A66")
    trait(painter, "#C9CDD4", 1.6, (0, 94.5), (LARGEUR, 94.5))
    for x in (12, 24, 60, 72):
        disque(painter, x, 91, 4, "#2B2E35")
        disque(painter, x, 91, 1.6, "#A9B0BC")

    # -- Marquise de fonte verte -----------------------------------------------
    for i in range(9):
        disque(painter, 2 + 14 * i, 10, 7, "#235645")
    remplir(
        painter,
        QRectF(0, 0, LARGEUR, 10),
        degrade(QRectF(0, 0, 1, 10), "#3B8069", "#235645"),
    )
    remplir(painter, QRectF(0, 8.5, LARGEUR, 1.6), OR[1])

    # -- Horloge ---------------------------------------------------------------
    remplir(painter, QRectF(56, 10, 4, 12), "#235645")
    disque(painter, 58, 43, 22.5, QColor(40, 40, 30, 50))
    disque(painter, 58, 41, 22, "#235645")
    disque(painter, 58, 41, 18.6, OR[1])
    disque(painter, 58, 41, 17.2, "#FFFDF6")
    for i in range(12):
        angle = math.pi * i / 6
        x, y = math.sin(angle), -math.cos(angle)
        debut = 12.5 if i % 3 == 0 else 14
        trait(
            painter,
            "#2A3440",
            2 if i % 3 == 0 else 1.2,
            (58 + debut * x, 41 + debut * y),
            (58 + 15.4 * x, 41 + 15.4 * y),
        )
    trait(painter, "#2A3440", 2.8, (58, 41), (51.5, 36.5))
    trait(painter, "#2A3440", 2.2, (58, 41), (68, 33.5))
    disque(painter, 58, 41, 2.2, "#C2384F")


# 6 -- Pays de prédilection : le temple et ses drapeaux ------------------------


def vignette_temple(painter: QPainter):
    """Le temple de marbre, et trois drapeaux devant ses colonnes."""

    remplir(painter, SCENE, degrade(SCENE, "#5E9BDD", "#CFE4F7", "#EAF3FB"))
    for x, haut, demi in ((11, 34, 7), (105, 34, 7), (21, 50, 5), (95, 50, 5)):
        cypres = courbe(
            (x, haut),
            (x + demi, haut + 18, x + demi, 84),
            (x - demi, 84),
            (x - demi, haut + 18, x, haut),
        )
        remplir(painter, cypres, "#3F6E58")

    # -- Fronton et architrave -------------------------------------------------
    remplir(painter, QRectF(28, 40, 60, 40), "#7D86A8")
    remplir(painter, QRectF(50, 46, 16, 34), "#4A4F78")
    remplir(painter, [(58, 12), (97, 33), (19, 33)], "#F7F8FC")
    remplir(painter, [(58, 17.5), (84, 31), (32, 31)], "#B9604F")
    disque(painter, 58, 26, 3.4, "#F1C65A")
    remplir(painter, QRectF(21, 33, 74, 7), "#E4E8F2")
    remplir(painter, QRectF(21, 39, 74, 1.6), "#B4BCD2")

    # -- Colonnes et marches ---------------------------------------------------
    for x in (25, 40, 68, 83):
        fut = QRectF(x, 42, 8, 38)
        remplir(painter, fut, degrade(fut, "#FFFFFF", "#D3DAE9", horizontal=True))
        remplir(painter, QRectF(x - 1.5, 40.5, 11, 3), "#FFFFFF")
    for retrait, y, couleur in (
        (17, 80, "#F4F6FB"),
        (11, 85, "#DDE3EF"),
        (4, 90, "#C5CDDF"),
    ):
        remplir(painter, QRectF(retrait, y, LARGEUR - 2 * retrait, 5.2), couleur)
    remplir(painter, QRectF(0, 95, LARGEUR, 5), "#9CA6BE")

    # -- Drapeaux --------------------------------------------------------------
    for x, haut, couleur, ombre in (
        (24, 50, "#3E7BD6", "#2D62B5"),
        (50, 42, "#E9554F", "#C63E3D"),
        (76, 56, "#F3B63B", "#D69A22"),
    ):
        trait(painter, "#8A6420", 2.2, (x, haut), (x, 97))
        toile = courbe(
            (x + 1, haut + 1),
            (x + 8, haut - 4, x + 14, haut + 5, x + 23, haut + 1),
            (x + 23, haut + 16),
            (x + 14, haut + 20, x + 8, haut + 11, x + 1, haut + 16),
        )
        fond = QLinearGradient(QPointF(x, 0), QPointF(x + 23, 0))
        for position, teinte in (
            (0, ombre),
            (0.35, couleur),
            (0.65, ombre),
            (1, couleur),
        ):
            fond.setColorAt(position, QColor(teinte))
        remplir(painter, toile, fond)
        disque(painter, x, haut - 1, 2.4, OR[1])


# 7 -- Calendrier des visites : la montgolfière au-dessus des champs -----------


def vignette_calendrier(painter: QPainter):
    """Une montgolfière, un cerf-volant et un ballon, au-dessus des champs."""

    remplir(painter, SCENE, degrade(SCENE, "#5C9FDC", "#A5D8F3", "#E4F4F8"))
    nuage = QPainterPath()
    nuage.setFillRule(Qt.FillRule.WindingFill)
    for x, y, rayon in ((14, 21, 4), (21, 17, 6), (28, 20.5, 4.5)):
        nuage.addEllipse(QPointF(x, y), rayon, rayon)
    nuage.addRect(QRectF(14, 20, 14, 5))
    remplir(painter, nuage, "#FBFDFF")

    # -- Collines et champs ----------------------------------------------------
    colline = courbe((0, 74), (0, 63), (28, 55, 60, 64), (90, 71, 116, 60), (116, 74))
    remplir(painter, colline, "#8DBE86")
    champs = QRectF(0, 72, LARGEUR, 14)
    remplir(painter, champs, degrade(champs, "#F0D47C", "#DDB352"))
    pre = courbe((0, 72), (67, 72), (61, 86), (0, 86))
    remplir(painter, pre, degrade(champs, "#9BCB6B", "#74B150"))
    for x, y, rayon in (
        (67, 72, 1.9),
        (65.5, 75.5, 2.4),
        (63.5, 79.5, 2.9),
        (61.5, 84, 3.4),
    ):
        disque(painter, x, y, rayon, "#3E7A41")

    # -- Poutre du temps -------------------------------------------------------
    poutre = QRectF(0, 86, LARGEUR, 14)
    remplir(painter, poutre, degrade(poutre, "#E3B981", "#CF9C62", "#B57F49"))
    trait(painter, "#F2D29C", 1, (0, 86.5), (LARGEUR, 86.5))
    for x in range(10, LARGEUR, 16):
        trait(painter, "#5A3318", 1.4, (x, 88), (x, 93))

    # -- Engins ----------------------------------------------------------------
    trait(painter, "#4B5B7E", 0.8, (28, 56), (30, 70), (26, 85))
    dessiner_ballon(painter, QPointF(28, 45), 21, COULEURS_CONTINENTS["Asia"])
    trait(painter, "#4B5B7E", 0.8, (91, 44), (93, 64), (90, 85))
    dessiner_queue(
        painter,
        QPointF(94, 51),
        21,
        1.2,
        (COULEURS_CONTINENTS["Oceania"], "#F6CB5A"),
        0.3,
    )
    painter.save()
    painter.translate(90, 35)
    painter.rotate(-13)
    dessiner_cerf_volant(
        painter, QPointF(0, 0), 27, COULEURS_CONTINENTS["Oceania"], "#F6CB5A", 0
    )
    painter.restore()
    Montgolfiere(
        taille=64,
        epaisseur_contour=0.9,
        epaisseur_cordes=0.9,
        couleur_ballon=COULEURS_CONTINENTS["Europe"],
        couleur_ballon_secondaire="#F6CB5A",
        couleur_ballon_centre="#9A6BC4",
        couleur_nacelle="#B98A55",
        couleur_nacelle_claire="#E2BE8A",
        afficher_tressage=False,
    ).dessiner(painter, QPointF(57, 5), phase_flamme=0)


# 8 -- Portrait : le parchemin de l'explorateur --------------------------------


def vignette_portrait(painter: QPainter):
    """Le parchemin et sa mappemonde, sur le cuir violet, avec une plume."""

    remplir(painter, SCENE, degrade(SCENE, "#6B3E90", "#472560"))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(QPen(QColor("#B48AD0"), 1.2, Qt.PenStyle.DashLine))
    painter.drawRoundedRect(SCENE.adjusted(6, 6, -6, -6), 5, 5)

    # -- Parchemin et ses rouleaux ---------------------------------------------
    remplir(painter, QRectF(22, 20, 68, 66), QColor(30, 10, 45, 80))
    papier = QRectF(22, 17, 66, 66)
    remplir(
        painter,
        papier,
        degrade(papier, "#EAD6A6", "#F8ECCB", "#EAD6A6", horizontal=True),
    )
    for y in (11, 79):
        rouleau = QRectF(17, y, 76, 10)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(degrade(rouleau, "#FBF1D6", "#E3CB95", "#B8985A"))
        painter.drawRoundedRect(rouleau, 5, 5)
        for x in (14.5, 95.5):
            disque(painter, x, y + 5, 4, degrade(QRectF(0, y, 1, 10), *OR))

    # -- Mappemonde ------------------------------------------------------------
    disque(painter, 53, 50, 24, "#8A6432")
    disque(painter, 53, 50, 22, "#D3E1DC")
    globe = QPainterPath()
    globe.addEllipse(QPointF(53, 50), 22, 22)
    terres = QPainterPath()
    for forme in (
        courbe(
            (34, 34),
            (46, 28, 58, 33),
            (57, 41, 48, 45),
            (44, 52, 40, 43),
            (33, 42, 34, 34),
        ),
        courbe((47, 51), (60, 48, 64, 58), (60, 66, 54, 71), (47, 64, 47, 51)),
        courbe((66, 32), (80, 36, 78, 52), (68, 50, 66, 32)),
    ):
        terres.addPath(forme)
    remplir(painter, terres.intersected(globe), "#C39A55")
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(QPen(QColor(110, 80, 40, 90), 0.8))
    painter.drawEllipse(QPointF(53, 50), 10, 22)
    painter.drawLine(QPointF(31, 50), QPointF(75, 50))

    # -- Plume -----------------------------------------------------------------
    remplir(
        painter,
        courbe((72, 78), (69, 50, 84, 28, 103, 17), (106, 40, 96, 64, 76, 77)),
        degrade(QRectF(70, 17, 34, 60), "#FFFFFF", "#CDBFE6", horizontal=True),
    )
    trait(painter, "#8C76B4", 1.4, (101, 20), (84, 51), (68, 88))


# 9 -- Image d'une vignette ----------------------------------------------------


def creer_image(dessin, largeur: float, hauteur: float, ratio: float) -> QPixmap:
    """
    Peint un décor qui couvre toute la zone, sans le déformer.

    ratio : nombre de pixels de l'écran par pixel de l'interface.
    """

    image = QPixmap(math.ceil(largeur * ratio), math.ceil(hauteur * ratio))
    image.fill(Qt.GlobalColor.transparent)
    echelle = max(image.width() / LARGEUR, image.height() / HAUTEUR)

    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.translate(image.width() / 2, image.height() / 2)
    painter.scale(echelle, echelle)
    painter.translate(-LARGEUR / 2, -HAUTEUR / 2)
    dessin(painter)
    painter.end()

    return image
