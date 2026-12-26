################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.043 – Cambodge                                                           #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPolygonF

# 1 -- Fonction de création du dessin ------------------------------------------


def draw_cambodia_icon(painter: QPainter, centre: QPointF, taille: float):
    """Les cinq tours d'Angkor Wat, leurs galeries et leur reflet dans le bassin."""

    painter.save()

    # Mise à l'échelle sur une base de 100 x 100
    painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
    painter.scale(taille / 100, taille / 100)

    # Palette de couleurs
    ciel = QColor("#D9D5C2")
    pierre = QColor("#C6A77B")
    pierre_claire = QColor("#DEC49A")
    pierre_foncee = QColor("#927657")
    ombre = QColor("#725D49")
    eau = QColor("#789E9F")
    reflet = QColor("#A9BDB2")
    vegetation = QColor("#829477")
    vegetation_foncee = QColor("#617A67")
    soleil = QColor("#E8B875")

    # Fonctions géométriques locales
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

    # 1. Ciel et arrière-plan
    rectangle(0, 0, 100, 100, ciel)

    ellipse(73, 9, 12, 12, soleil)

    # Végétation à l'arrière du temple
    ellipse(0, 34, 28, 27, vegetation)
    ellipse(73, 32, 30, 30, vegetation)

    # 2. Bassin et sol
    rectangle(0, 77, 100, 23, eau)
    rectangle(0, 77, 100, 3, vegetation_foncee)

    # Reflets dans l'eau
    rectangle(9, 84, 23, 1, reflet)
    rectangle(68, 87, 22, 1, reflet)
    rectangle(40, 93, 18, 1, reflet)

    # 3. Socle du temple
    polygone([(9, 78), (15, 70), (85, 70), (91, 78)], pierre_foncee)

    rectangle(14, 67, 72, 7, pierre)

    # Marches et niveaux successifs
    rectangle(20, 62, 60, 6, pierre_claire)
    rectangle(25, 57, 50, 5, pierre)
    rectangle(29, 53, 42, 4, pierre_claire)

    # 4. Galeries inférieures
    rectangle(20, 43, 60, 11, pierre)

    # Ombres des ouvertures
    for x in [23, 34, 45, 56, 67]:
        rectangle(x, 45, 5, 9, ombre)

    # Piliers
    for x in [21, 32, 43, 54, 65, 76]:
        rectangle(x, 43, 2, 11, pierre_claire)

    # Corniche
    rectangle(18, 41, 64, 3, pierre_foncee)
    rectangle(21, 39, 58, 2, pierre_claire)

    # 5. Les cinq tours d'Angkor Wat
    def dessiner_tour(x, base, largeur, hauteur):

        # Corps inférieur
        rectangle(
            x - largeur * 0.30,
            base - hauteur * 0.42,
            largeur * 0.60,
            hauteur * 0.42,
            pierre,
        )

        # Étage intermédiaire
        polygone(
            [
                (x - largeur * 0.42, base - hauteur * 0.42),
                (x - largeur * 0.30, base - hauteur * 0.62),
                (x + largeur * 0.30, base - hauteur * 0.62),
                (x + largeur * 0.42, base - hauteur * 0.42),
            ],
            pierre_claire,
        )

        # Étage supérieur
        polygone(
            [
                (x - largeur * 0.30, base - hauteur * 0.62),
                (x - largeur * 0.20, base - hauteur * 0.79),
                (x + largeur * 0.20, base - hauteur * 0.79),
                (x + largeur * 0.30, base - hauteur * 0.62),
            ],
            pierre,
        )

        # Sommet en forme de lotus
        polygone(
            [
                (x - largeur * 0.20, base - hauteur * 0.79),
                (x - largeur * 0.15, base - hauteur * 0.91),
                (x - largeur * 0.10, base - hauteur * 0.96),
                (x, base - hauteur),
                (x + largeur * 0.10, base - hauteur * 0.96),
                (x + largeur * 0.15, base - hauteur * 0.91),
                (x + largeur * 0.20, base - hauteur * 0.79),
            ],
            pierre_claire,
        )

        # Détails horizontaux
        rectangle(
            x - largeur * 0.27,
            base - hauteur * 0.59,
            largeur * 0.54,
            1.5,
            pierre_foncee,
        )

        rectangle(
            x - largeur * 0.18,
            base - hauteur * 0.77,
            largeur * 0.36,
            1.2,
            pierre_foncee,
        )

        # Petite ouverture
        rectangle(
            x - largeur * 0.09,
            base - hauteur * 0.30,
            largeur * 0.18,
            hauteur * 0.16,
            ombre,
        )

    # Tours arrière : deux de chaque côté
    dessiner_tour(29, 42, 12, 28)
    dessiner_tour(71, 42, 12, 28)

    # Tours intermédiaires
    dessiner_tour(39, 43, 14, 32)
    dessiner_tour(61, 43, 14, 32)

    # Tour centrale, plus haute et dominante
    dessiner_tour(50, 43, 21, 43)

    # 6. Quelques détails architecturaux
    rectangle(18, 52, 64, 2, pierre_foncee)

    for x in [24, 35, 46, 57, 68, 77]:
        ellipse(x, 48, 2, 2, pierre_claire)

    # 7. Reflet simplifié des tours dans le bassin
    polygone([(39, 80), (44, 80), (46, 86), (43, 86)], reflet)

    polygone([(54, 80), (59, 80), (57, 86), (54, 86)], reflet)

    # 8. Quelques plantes au premier plan
    for x in [5, 93]:
        rectangle(x, 73, 2, 7, vegetation_foncee)
        polygone([(x + 1, 74), (x - 3, 69), (x + 1, 71)], vegetation)

        polygone([(x + 1, 73), (x + 5, 68), (x + 2, 71)], vegetation)

    painter.restore()
