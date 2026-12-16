################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.XXX – Irak                                                              #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPainterPath, QPen, QPolygonF

# 1 -- Fonction de création du dessin ------------------------------------------


def draw_iraq_icon(painter: QPainter, centre: QPointF, taille: float):

    painter.save()

    # Mise à l'échelle pour travailler sur une base de 100 x 100
    painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
    painter.scale(taille / 100, taille / 100)

    # Palette de couleurs
    bleu_fonce = QColor("#174D78")
    bleu = QColor("#236A96")
    bleu_clair = QColor("#398BA5")
    turquoise = QColor("#69AFAF")
    creme = QColor("#E8D6A9")
    dore = QColor("#D6AE65")
    sable = QColor("#C69C69")
    ombre = QColor("#103B60")

    # Fonctions géométriques locales
    def polygone(points, couleur):
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(couleur)
        painter.drawPolygon(QPolygonF([QPointF(x, y) for x, y in points]))

    def rectangle(x, y, largeur, hauteur, couleur):
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(couleur)
        painter.drawRect(QRectF(x, y, largeur, hauteur))

    def rosette(x, y, rayon=3):
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(dore)
        painter.drawEllipse(QPointF(x, y), rayon, rayon)

        painter.setBrush(bleu_fonce)
        painter.drawEllipse(QPointF(x, y), rayon * 0.35, rayon * 0.35)

    # 1. Sol et fond
    rectangle(0, 0, 100, 100, QColor("#E8DCC2"))
    rectangle(0, 88, 100, 12, sable)

    # 2. Silhouette générale de la porte
    rectangle(9, 23, 82, 67, bleu_fonce)

    # Tours latérales
    rectangle(9, 23, 24, 67, bleu)
    rectangle(67, 23, 24, 67, bleu)

    # Partie supérieure centrale
    rectangle(33, 23, 34, 20, bleu_clair)

    # Créneaux des tours
    for x in [9, 17, 25, 67, 75, 83]:
        rectangle(x, 17, 5, 8, bleu_fonce)

    # Décorations du sommet
    for x in [13, 21, 29, 71, 79, 87]:
        rectangle(x, 23, 2, 4, turquoise)

    # 3. Encadrement de l'arche centrale
    rectangle(31, 39, 38, 51, creme)

    arche = QPainterPath()
    arche.moveTo(35, 88)
    arche.lineTo(35, 57)
    arche.cubicTo(35, 34, 65, 34, 65, 57)
    arche.lineTo(65, 88)
    arche.closeSubpath()

    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(ombre)
    painter.drawPath(arche)

    # Bordure intérieure de l'arche
    arche_interieure = QPainterPath()
    arche_interieure.moveTo(38, 88)
    arche_interieure.lineTo(38, 57)
    arche_interieure.cubicTo(38, 39, 62, 39, 62, 57)
    arche_interieure.lineTo(62, 88)
    arche_interieure.closeSubpath()

    painter.setBrush(bleu_fonce)
    painter.drawPath(arche_interieure)

    # 4. Frises décoratives de briques vernissées
    for x in [35, 43, 51, 59]:
        rectangle(x, 27, 5, 3, turquoise)

    for x in [35, 43, 51, 59]:
        rosette(x + 2.5, 35, 1.5)

    # Rosettes sur les tours
    for x in [21, 79]:
        for y in [29, 52, 75]:
            rosette(x, y, 2.5)

    # Bandes horizontales
    for y in [39, 64, 87]:
        rectangle(10, y, 23, 2, turquoise)
        rectangle(67, y, 23, 2, turquoise)

    # 5. Animaux en relief : taureaux et dragons
    def dessiner_taureau(x, y, miroir=False):

        painter.save()

        if miroir:
            painter.translate(2 * x + 12, 0)
            painter.scale(-1, 1)
            x = 0

        # Corps
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(creme)
        painter.drawEllipse(QRectF(x, y, 12, 6))

        # Tête et museau
        painter.drawEllipse(QRectF(x + 10, y - 2, 5, 5))

        # Cornes
        polygone([(x + 11, y - 1), (x + 9, y - 5), (x + 13, y - 2)], dore)

        polygone([(x + 14, y - 1), (x + 17, y - 5), (x + 15, y + 1)], dore)

        # Pattes
        rectangle(x + 2, y + 5, 2, 5, creme)
        rectangle(x + 8, y + 5, 2, 5, creme)

        # Queue
        painter.setPen(QPen(creme, 1.2))
        painter.drawLine(QPointF(x + 1, y + 2), QPointF(x - 2, y + 5))

        painter.restore()

    def dessiner_dragon(x, y, miroir=False):

        painter.save()

        if miroir:
            painter.translate(2 * x + 15, 0)
            painter.scale(-1, 1)
            x = 0

        # Corps allongé
        polygone(
            [
                (x + 1, y + 3),
                (x + 5, y),
                (x + 11, y + 1),
                (x + 13, y + 5),
                (x + 9, y + 8),
                (x + 3, y + 7),
            ],
            dore,
        )

        # Cou et tête
        polygone(
            [
                (x + 10, y + 3),
                (x + 12, y - 2),
                (x + 15, y - 4),
                (x + 16, y - 1),
                (x + 13, y + 2),
            ],
            creme,
        )

        # Petite corne
        polygone([(x + 13, y - 3), (x + 12, y - 7), (x + 15, y - 4)], dore)

        # Queue
        polygone(
            [(x + 2, y + 4), (x - 3, y + 1), (x - 1, y + 6), (x + 2, y + 6)], creme
        )

        # Pattes
        rectangle(x + 4, y + 7, 2, 4, creme)
        rectangle(x + 10, y + 7, 2, 4, creme)

        painter.restore()

    # Alternance des animaux sur les deux tours
    dessiner_dragon(14, 43)
    dessiner_taureau(13, 67)
    dessiner_taureau(72, 43)
    dessiner_dragon(72, 67, miroir=True)

    # 6. Détails de briques sur les tours
    for x in [13, 19, 25, 71, 77, 83]:
        rectangle(x, 82, 3, 3, turquoise)

    # 7. Petite ligne de base
    rectangle(7, 89, 86, 3, ombre)

    # Fin du dessin
    painter.restore()
