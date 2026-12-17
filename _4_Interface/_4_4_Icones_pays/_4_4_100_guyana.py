################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.100 – Guyana                                                             #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import random

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QColor,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QRadialGradient,
)

# 1 -- Fonction de création du dessin ------------------------------------------


def draw_guyana_icon(painter: QPainter, centre: QPointF, taille: float):
    """Chutes de Kaieteur, vues en perspective (dessin sur une zone 100 x 100)."""

    # Graine fixe : le feuillage est identique à chaque rafraîchissement
    hasard = random.Random(4100)

    def forme(depart, *segments):
        """Contour fermé : (x, y) = droite, (cx, cy, x, y) = courbe."""
        path = QPainterPath(QPointF(*depart))
        for s in segments:
            if len(s) == 2:
                path.lineTo(*s)
            else:
                path.quadTo(*s)
        path.closeSubpath()
        return path

    def degrade(y1, y2, *couleurs):
        g = QLinearGradient(0, y1, 0, y2)
        for i, couleur in enumerate(couleurs):
            g.setColorAt(i / (len(couleurs) - 1), QColor(couleur))
        return g

    def remplir(path, brosse):
        painter.fillPath(path, brosse)

    def trait(path, couleur, largeur):
        pen = QPen(QColor(couleur), largeur)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.strokePath(path, pen)

    def feuillage(path, couleurs, nombre, rayon):
        """Couvre une forme de petites cimes d'arbres."""
        zone = path.boundingRect()
        painter.save()
        painter.setClipPath(path, Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)
        points = [
            (
                hasard.uniform(zone.left(), zone.right()),
                hasard.uniform(zone.top(), zone.bottom()),
            )
            for _ in range(nombre)
        ]
        # Du fond vers l'avant, pour que les cimes se chevauchent correctement
        for x, y in sorted(points, key=lambda p: p[1]):
            r = rayon * hasard.uniform(0.7, 1.3)
            painter.setBrush(QColor(couleurs[0]))
            painter.drawEllipse(QPointF(x, y), r, r * 0.85)
            painter.setBrush(QColor(couleurs[1]))
            painter.drawEllipse(QPointF(x - r * 0.2, y - r * 0.3), r * 0.6, r * 0.45)
        painter.restore()

    def brume(x, y, rx, ry, opacite):
        g = QRadialGradient(0, 0, 1)
        g.setColorAt(0.0, QColor(245, 248, 244, opacite))
        g.setColorAt(0.5, QColor(240, 245, 240, opacite // 2))
        g.setColorAt(1.0, QColor(240, 245, 240, 0))
        painter.save()
        painter.translate(x, y)
        painter.scale(rx, ry)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(g)
        painter.drawEllipse(QPointF(0, 0), 1, 1)
        painter.restore()

    painter.save()

    try:

        # Mise à l'échelle sur une zone de 100 x 100
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)

        # 1.1 -- Ciel et reliefs lointains
        painter.fillRect(QRectF(0, 0, 100, 100), degrade(0, 30, "#8FBBD3", "#E4EEEA"))

        remplir(
            forme(
                (0, 23),
                (14, 14, 27, 21),
                (38, 15, 50, 21),
                (66, 12, 80, 20),
                (90, 15, 100, 19),
                (100, 40),
                (0, 40),
            ),
            QColor("#9DB5B0"),
        )

        # 1.2 -- Plateau boisé à l'horizon
        plateau = forme(
            (0, 25), (20, 22, 40, 25), (60, 23, 100, 24), (100, 42), (0, 42)
        )
        remplir(plateau, QColor("#587F68"))
        feuillage(plateau, ("#4B735B", "#6D9273"), 170, 1.6)

        # 1.3 -- Rivière Potaro (eau brune) qui arrive sur le plateau
        riviere = forme(
            (55, 24),
            (58, 24),
            (56, 27, 62, 29),
            (69, 31, 67, 35),
            (33, 35),
            (36, 31, 47, 29),
            (57, 27, 55, 24),
        )
        remplir(riviere, degrade(24, 35, "#B9B7A0", "#8A6440"))

        # 1.4 -- Fond de la gorge (amphithéâtre rocheux derrière la chute)
        fond = forme((22, 33), (78, 33), (76, 83), (24, 83))
        remplir(fond, degrade(33, 83, "#8E644A", "#4A4A3E"))
        for x in (26, 30, 70, 74):
            trait(forme((x, 36), (x + 1, 52, x, 68)), "#6B4A38", 1.0)

        # 1.5 -- La chute : un large rideau blanc
        chute = forme(
            (35, 34.5),
            (50, 33.5, 65, 34.5),
            (66.5, 37, 66, 42),
            (66, 60, 69, 82),
            (31, 82),
            (34, 60, 34, 42),
            (33.5, 37, 35, 34.5),
        )
        remplir(chute, degrade(34, 82, "#C9A477", "#F4EBD8", "#FFFFFF", "#E3EEEC"))

        # Filets d'eau : ils s'écartent légèrement en tombant
        painter.save()
        painter.setClipPath(chute, Qt.ClipOperation.IntersectClip)
        for i in range(17):
            x = 35.5 + i * 1.82 + hasard.uniform(-0.5, 0.5)
            ecart = (x - 50) * 0.13
            debut = hasard.uniform(36, 45)
            couleur = "#FFFFFF" if i % 2 else "#A9C6C8"
            trait(
                forme(
                    (x, debut),
                    (x + ecart * 0.3, 60, x + ecart, 82),
                    (x + ecart * 0.3, 60, x, debut),
                ),
                couleur,
                hasard.uniform(0.5, 1.1),
            )
        painter.restore()

        # Rebord où l'eau bascule
        trait(
            forme((35, 34.6), (50, 33.4, 65, 34.6), (50, 33.4, 35, 34.6)),
            "#FBF3E0",
            1.1,
        )

        # 1.6 -- Falaises latérales : elles avancent vers le spectateur
        gauche = forme(
            (0, 28),
            (20, 31),
            (35, 34.5),
            (33, 46),
            (34, 60),
            (30, 72),
            (31, 84),
            (0, 92),
        )
        remplir(gauche, degrade(30, 84, "#C58A62", "#8C5F47", "#55463A"))

        droite = forme(
            (100, 27),
            (81, 31),
            (65, 34.5),
            (67, 45),
            (65, 58),
            (70, 71),
            (69, 84),
            (100, 92),
        )
        remplir(droite, degrade(30, 84, "#A9704F", "#754F3D", "#453A32"))

        # Contreforts : une face éclairée et une ombre, de plus en plus
        # larges vers les bords (effet de perspective)
        for x, haut, bas, larg in (
            (31, 36, 66, 2.6),
            (22, 36, 72, 4.2),
            (9, 34, 75, 6.0),
        ):
            for cote, clair, ombre in (
                (1, "#D39A6E", "#684532"),
                (-1, "#B47D58", "#543A2D"),
            ):
                # cote = 1 : falaise de gauche ; -1 : falaise de droite
                xc = 50 + cote * (x - 50)
                d = cote * larg
                remplir(
                    forme(
                        (xc, haut),
                        (xc + d * 0.7, haut + 1),
                        (xc + d * 0.4, 52, xc + d, bas),
                        (xc, bas + 4),
                        (xc - d * 0.3, 50, xc, haut),
                    ),
                    degrade(haut, bas + 4, clair, "#66493A"),
                )
                remplir(
                    forme(
                        (xc + d * 0.7, haut + 1),
                        (xc + d * 1.25, haut),
                        (xc + d, 50, xc + d * 1.4, bas),
                        (xc + d, bas),
                        (xc + d * 0.4, 52, xc + d * 0.7, haut + 1),
                    ),
                    QColor(ombre),
                )

        # Strates rocheuses qui fuient vers la chute
        for y_bord, y_chute in ((41, 42), (52, 50), (64, 59)):
            trait(
                forme(
                    (0, y_bord),
                    (17, y_bord - 1, 33, y_chute),
                    (17, y_bord - 1, 0, y_bord),
                ),
                "#4A3328",
                0.45,
            )
            trait(
                forme(
                    (100, y_bord),
                    (83, y_bord - 1, 67, y_chute),
                    (83, y_bord - 1, 100, y_bord),
                ),
                "#3F2B22",
                0.45,
            )

        # Végétation au sommet des falaises
        for sommet in (
            forme((0, 22), (18, 24, 36, 32.5), (36, 36), (20, 35, 0, 36)),
            forme((100, 21), (82, 24, 64, 32.5), (64, 36), (80, 35, 100, 35)),
        ):
            remplir(sommet, QColor("#2F5B41"))
            feuillage(sommet, ("#356448", "#5F8C58"), 75, 2.0)

        # Fond sombre de la gorge
        remplir(
            forme((24, 78), (76, 78), (100, 92), (100, 100), (0, 100), (0, 90)),
            QColor("#2C4A38"),
        )

        # 1.7 -- Brume au pied de la chute
        brume(50, 80, 27, 13, 250)

        # 1.8 -- Rivière en contrebas, qui serpente vers le spectateur
        aval = forme(
            (36, 79),
            (64, 79),
            (68, 85, 56, 89),
            (52, 92, 68, 100),
            (30, 100),
            (50, 92, 40, 88),
            (30, 84, 36, 79),
        )
        remplir(aval, degrade(79, 100, "#C4D6D1", "#8A7452", "#5E4429"))
        trait(forme((46, 85), (54, 88, 50, 92), (54, 88, 46, 85)), "#C9D3C4", 0.8)

        # 1.9 -- Versants boisés de la gorge
        versant_g = forme(
            (0, 62), (16, 68, 32, 77), (44, 87, 42, 90), (50, 93, 31, 100), (0, 100)
        )
        versant_d = forme(
            (100, 60), (84, 67, 68, 77), (60, 83, 57, 90), (52, 93, 67, 100), (100, 100)
        )
        for versant in (versant_g, versant_d):
            remplir(versant, QColor("#274D37"))
            feuillage(versant, ("#2D5A3D", "#4F8250"), 140, 2.6)

        brume(50, 79, 20, 8, 200)
        brume(40, 74, 12, 7, 120)
        brume(61, 75, 11, 7, 110)

        # 1.10 -- Premier plan sombre (renforce la profondeur)
        for premier_plan in (
            forme((0, 83), (10, 82, 17, 90), (25, 92, 27, 100), (0, 100)),
            forme((100, 80), (90, 81, 85, 89), (76, 92, 74, 100), (100, 100)),
        ):
            remplir(premier_plan, QColor("#183425"))
            feuillage(premier_plan, ("#1C3D2A", "#356340"), 45, 3.2)

    finally:
        painter.restore()
