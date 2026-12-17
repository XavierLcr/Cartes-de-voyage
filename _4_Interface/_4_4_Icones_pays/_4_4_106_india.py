################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.106 – Inde                                                               #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPainterPath, QPolygonF

# 1 -- Fonction de création du dessin ------------------------------------------


def draw_india_icon(painter: QPainter, centre: QPointF, taille: float):

    painter.save()

    # Mise à l'échelle du dessin
    facteur = taille / 100
    painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
    painter.scale(facteur, facteur)

    # Palette de couleurs
    marbre = QColor("#F0E9D9")
    marbre_clair = QColor("#FFF9EB")
    marbre_ombre = QColor("#D8D0C1")
    details = QColor("#B98B65")
    bleu = QColor("#9CBCC5")
    eau = QColor("#8FBBC3")
    eau_claire = QColor("#C0D8D8")
    vert = QColor("#819B7C")

    # Outils de dessin
    def polygone(points, couleur):
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(couleur)
        painter.drawPolygon(QPolygonF([QPointF(x, y) for x, y in points]))

    def rectangle(x, y, largeur, hauteur, couleur):
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(couleur)
        painter.drawRect(QRectF(x, y, largeur, hauteur))

    def ellipse(x, y, largeur, hauteur, couleur):
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(couleur)
        painter.drawEllipse(QRectF(x, y, largeur, hauteur))

    # 1. -- Bassin et végétation -----------------------------------------------

    rectangle(5, 85, 90, 10, eau)
    rectangle(9, 88, 82, 2, eau_claire)

    # Quelques reflets dans l'eau
    rectangle(27, 90, 15, 1, marbre_clair)
    rectangle(58, 90, 19, 1, marbre_clair)

    # Végétation discrète
    ellipse(7, 77, 9, 11, vert)
    ellipse(84, 77, 9, 11, vert)

    # 2. -- Socle du monument --------------------------------------------------

    polygone([(12, 79), (88, 79), (94, 85), (6, 85)], marbre_ombre)
    rectangle(12, 76, 76, 4, marbre)
    rectangle(17, 72, 66, 4, marbre_clair)

    # 3. -- Les quatre minarets ------------------------------------------------

    def dessiner_minaret(x):

        # Base
        rectangle(x - 4, 43, 8, 29, marbre)
        rectangle(x - 5, 69, 10, 4, marbre_ombre)

        # Balcon inférieur
        rectangle(x - 5, 57, 10, 2, marbre_ombre)
        rectangle(x - 4, 58, 8, 2, marbre_clair)

        # Balcon supérieur
        rectangle(x - 5, 47, 10, 2, marbre_ombre)
        rectangle(x - 4, 49, 8, 2, marbre_clair)

        # Petite ouverture
        rectangle(x - 1, 62, 2, 5, bleu)

        # Toit conique
        polygone([(x - 4, 43), (x, 36), (x + 4, 43)], marbre_clair)
        rectangle(x - 1, 34, 2, 3, details)

    dessiner_minaret(17)
    dessiner_minaret(83)

    # 4. -- Corps principal du Taj Mahal ---------------------------------------

    # Façade principale
    rectangle(25, 49, 50, 23, marbre)
    rectangle(28, 46, 44, 26, marbre_clair)

    # Les ailes latérales
    rectangle(21, 54, 7, 18, marbre_ombre)
    rectangle(72, 54, 7, 18, marbre_ombre)

    # Corniche supérieure
    rectangle(24, 46, 52, 3, marbre_ombre)
    rectangle(27, 44, 46, 2, marbre_clair)

    # 5. -- Grand arc central --------------------------------------------------

    arche = QPainterPath()
    arche.moveTo(40, 72)
    arche.lineTo(40, 57)
    arche.cubicTo(40, 45, 60, 45, 60, 57)
    arche.lineTo(60, 72)
    arche.closeSubpath()

    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(bleu)
    painter.drawPath(arche)

    # Encadrement de l'arche
    arche_exterieur = QPainterPath()
    arche_exterieur.moveTo(37, 72)
    arche_exterieur.lineTo(37, 57)
    arche_exterieur.cubicTo(37, 41, 63, 41, 63, 57)
    arche_exterieur.lineTo(63, 72)
    arche_exterieur.lineTo(60, 72)
    arche_exterieur.lineTo(60, 57)
    arche_exterieur.cubicTo(60, 45, 40, 45, 40, 57)
    arche_exterieur.lineTo(40, 72)
    arche_exterieur.closeSubpath()

    painter.setBrush(marbre_ombre)
    painter.drawPath(arche_exterieur)

    # 6. -- Dôme central -------------------------------------------------------

    # Tambour du dôme
    rectangle(43, 39, 14, 7, marbre_ombre)
    rectangle(45, 37, 10, 4, marbre_clair)

    # Grand dôme en forme de bulbe
    dome = QPainterPath()
    dome.moveTo(36, 39)
    dome.cubicTo(36, 28, 41, 18, 50, 17)
    dome.cubicTo(59, 18, 64, 28, 64, 39)
    dome.closeSubpath()

    painter.setBrush(marbre_clair)
    painter.drawPath(dome)

    # Contour inférieur du dôme
    rectangle(36, 38, 28, 2, marbre_ombre)

    # Pointe du dôme
    rectangle(49, 14, 2, 4, details)
    ellipse(48, 12, 4, 3, details)
    rectangle(49, 10, 2, 3, details)

    # 7. -- Petits dômes latéraux ----------------------------------------------

    def dessiner_petit_dome(x, y):

        petit = QPainterPath()
        petit.moveTo(x - 5, y)
        petit.cubicTo(x - 5, y - 6, x - 3, y - 10, x, y - 11)
        petit.cubicTo(x + 3, y - 10, x + 5, y - 6, x + 5, y)
        petit.closeSubpath()

        painter.setBrush(marbre_clair)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawPath(petit)

        rectangle(x - 5, y - 1, 10, 2, marbre_ombre)
        rectangle(x - 1, y - 13, 2, 3, details)

    dessiner_petit_dome(33, 48)
    dessiner_petit_dome(67, 48)

    # 8. -- Détails architecturaux ---------------------------------------------

    # Petites fenêtres latérales
    for x in (31, 69):
        rectangle(x - 2, 57, 4, 8, bleu)
        ellipse(x - 2, 55, 4, 4, marbre_ombre)

    # Décorations de la façade
    for x in (35, 65):
        ellipse(x - 1, 51, 2, 2, details)

    # Motif décoratif au sommet de l'arche
    ellipse(48, 44, 4, 4, details)

    # 9. -- Détails du bassin --------------------------------------------------

    rectangle(43, 86, 14, 1, marbre_clair)
    rectangle(48, 87, 4, 5, marbre_ombre)
    rectangle(45, 92, 10, 1, eau_claire)

    painter.restore()
