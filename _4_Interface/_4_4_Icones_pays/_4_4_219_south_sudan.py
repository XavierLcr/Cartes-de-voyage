################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.219 – Soudan du Sud                                                      #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math
import random

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QLinearGradient, QPainter, QPainterPath, QPen

# 1 -- Fonction de création du dessin ------------------------------------------


def draw_south_sudan_icon(
    painter: QPainter,
    centre: QPointF,
    taille: float,
):
    """Migration des cobs à oreilles blanches dans la savane de Boma-Badingilo."""

    hasard = random.Random(4219)  # végétation identique à chaque affichage

    # Palette : herbes vert-doré, terre ocre et robes rousses des cobs.
    ciel_haut = "#A9C9D0"
    ciel_bas = "#E7D7B3"
    herbe_claire = "#B6A94E"
    herbe = "#849343"
    herbe_sombre = "#53683B"
    terre = "#A18B50"
    robe = "#B96532"
    robe_claire = "#D58A48"
    robe_sombre = "#79432D"
    ivoire = "#F3E9D1"
    noir = "#302D27"

    def forme(depart, *segments):
        """Contour fermé : (x, y) = droite, (cx, cy, x, y) = courbe quadratique."""
        path = QPainterPath(QPointF(*depart))
        for seg in segments:
            if len(seg) == 2:
                path.lineTo(*seg)
            else:
                path.quadTo(*seg)
        path.closeSubpath()
        return path

    def poly(points):
        return forme(points[0], *points[1:])

    def degrade_x(x1, x2, *couleurs):
        g = QLinearGradient(x1, 0, x2, 0)
        for i, couleur in enumerate(couleurs):
            g.setColorAt(i / (len(couleurs) - 1), QColor(couleur))
        return g

    def degrade_y(y1, y2, *couleurs):
        g = QLinearGradient(0, y1, 0, y2)
        for i, couleur in enumerate(couleurs):
            g.setColorAt(i / (len(couleurs) - 1), QColor(couleur))
        return g

    def remplir(path, couleur):
        brosse = QColor(couleur) if isinstance(couleur, str) else couleur
        painter.setPen(Qt.PenStyle.NoPen)
        painter.fillPath(path, brosse)

    def trait(p1, p2, couleur, epaisseur):
        pen = QPen(QColor(couleur) if isinstance(couleur, str) else couleur, epaisseur)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawLine(QPointF(*p1), QPointF(*p2))
        painter.setPen(Qt.PenStyle.NoPen)

    def disque(x, y, rx, ry, couleur, contour=None, epaisseur=0.25):
        painter.setBrush(QColor(couleur) if isinstance(couleur, str) else couleur)
        if contour is None:
            painter.setPen(Qt.PenStyle.NoPen)
        else:
            painter.setPen(QPen(QColor(contour), epaisseur))
        painter.drawEllipse(QPointF(x, y), rx, ry)
        painter.setPen(Qt.PenStyle.NoPen)

    def touffe_herbe(x, y, echelle=1.0, couleur=herbe_sombre):
        """Quelques brins élancés, dessinés en silhouette."""
        for dx, hauteur in ((-1.2, 2.8), (-0.45, 4.2), (0.25, 3.2), (1.0, 2.5)):
            trait(
                (x + dx * echelle, y),
                (x + dx * echelle * 0.65, y - hauteur * echelle),
                couleur,
                0.42 * echelle,
            )

    def acacia(cx, cy, echelle=1.0, couleur="#526142"):
        """Acacia parasol à l'horizon, en silhouette simplifiée."""
        trait(
            (cx, cy),
            (cx - 0.35 * echelle, cy - 8.0 * echelle),
            "#705B3C",
            1.0 * echelle,
        )
        trait(
            (cx - 0.15 * echelle, cy - 4.0 * echelle),
            (cx - 4.0 * echelle, cy - 7.0 * echelle),
            "#705B3C",
            0.65 * echelle,
        )
        trait(
            (cx - 0.2 * echelle, cy - 5.2 * echelle),
            (cx + 4.0 * echelle, cy - 7.4 * echelle),
            "#705B3C",
            0.65 * echelle,
        )
        disque(cx, cy - 8.4 * echelle, 5.2 * echelle, 1.8 * echelle, couleur)
        disque(
            cx - 3.5 * echelle,
            cy - 8.0 * echelle,
            2.6 * echelle,
            1.4 * echelle,
            couleur,
        )
        disque(
            cx + 3.6 * echelle,
            cy - 8.2 * echelle,
            2.9 * echelle,
            1.35 * echelle,
            couleur,
        )

    def antilope(
        cx, cy, echelle=1.0, orientation=1, male=False, lointaine=False, couleur=None
    ):
        """Cob à oreilles blanches de profil, tourné vers la droite par défaut.

        Les mâles portent des cornes en S. Les femelles sont plus petites
        et dépourvues de cornes. L'orientation permet de retourner l'animal.
        """
        couleur_corps = couleur or (robe_sombre if male else robe_claire)
        couleur_ombre = "#633A2B" if male else "#95603A"
        if lointaine:
            couleur_corps = couleur or "#98603A"
            couleur_ombre = "#68452E"

        painter.save()
        painter.translate(cx, cy)
        painter.scale(echelle * orientation, echelle)

        # Silhouette des pattes arrière et avant, derrière le corps.
        ep = 1.05 if not lointaine else 0.8
        for depart, coude, pied in (
            ((-5.0, -0.5), (-5.9, 4.0), (-6.7, 9.0)),
            ((-2.7, 0.2), (-2.0, 4.5), (-1.9, 9.0)),
            ((2.5, 0.0), (2.1, 4.6), (1.8, 9.1)),
            ((4.8, -0.8), (5.5, 3.9), (6.2, 9.0)),
        ):
            trait(depart, coude, couleur_ombre, ep)
            trait(coude, pied, couleur_corps, ep * 0.82)
            trait(
                (pied[0] - 0.35, pied[1]),
                (pied[0] + 0.75, pied[1]),
                noir,
                0.85 if not lointaine else 0.6,
            )

        # Jarrets et genoux légèrement marqués.
        if not lointaine:
            for x, y in ((-5.9, 4.0), (-2.0, 4.5), (2.1, 4.6), (5.5, 3.9)):
                disque(x, y, 0.48, 0.52, couleur_corps)

        # Corps : dos plus sombre, flanc roux et ventre clair.
        corps = QPainterPath(QPointF(-7.3, -2.0))
        corps.quadTo(-6.8, -6.2, -1.5, -6.0)
        corps.quadTo(4.0, -6.1, 6.0, -2.5)
        corps.quadTo(7.0, 0.4, 3.2, 1.6)
        corps.quadTo(-2.2, 2.4, -6.7, 0.4)
        corps.quadTo(-8.1, -0.2, -7.3, -2.0)
        remplir(corps, degrade_y(-6.2, 2.2, couleur_corps, robe if male else "#C17A3E"))

        # Ventre clair et petite zone blanche sur le flanc inférieur.
        ventre = QPainterPath(QPointF(-4.3, 0.35))
        ventre.quadTo(0.0, 2.7, 4.1, 0.9)
        ventre.quadTo(1.0, 2.7, -3.1, 2.0)
        ventre.quadTo(-4.5, 1.4, -4.3, 0.35)
        remplir(ventre, "#E8D4AE")

        # Encolure inclinée vers l'avant.
        cou = QPainterPath(QPointF(2.9, -4.9))
        cou.quadTo(4.0, -7.0, 6.5, -9.1)
        cou.lineTo(9.0, -8.0)
        cou.quadTo(7.8, -4.0, 6.0, -1.3)
        cou.quadTo(4.8, -0.5, 3.0, -1.6)
        cou.closeSubpath()
        remplir(cou, couleur_corps)

        # Gorge et dessous du cou crème.
        gorge = QPainterPath(QPointF(5.5, -2.0))
        gorge.quadTo(7.4, -4.4, 8.3, -7.7)
        gorge.lineTo(9.0, -7.9)
        gorge.quadTo(8.1, -3.5, 6.0, -0.5)
        gorge.closeSubpath()
        remplir(gorge, "#E8D9BD")

        # Tête allongée et museau.
        tete = QPainterPath(QPointF(6.7, -9.0))
        tete.quadTo(8.0, -11.0, 10.6, -10.0)
        tete.quadTo(12.1, -9.3, 11.6, -8.1)
        tete.quadTo(10.0, -7.2, 8.0, -7.8)
        tete.quadTo(6.8, -8.0, 6.7, -9.0)
        remplir(tete, couleur_corps)
        disque(11.0, -8.55, 1.05, 0.62, "#D8B48A")
        disque(11.73, -8.48, 0.22, 0.19, noir)

        # Masque facial clair et oreilles blanches, distinctifs du white-eared kob.
        masque = QPainterPath(QPointF(8.5, -9.9))
        masque.quadTo(9.7, -10.5, 11.0, -9.6)
        masque.quadTo(10.7, -8.9, 9.4, -8.6)
        masque.quadTo(8.3, -8.6, 8.5, -9.9)
        remplir(masque, ivoire)
        # Oreille proche, longue et pointue.
        remplir(poly([(7.4, -9.5), (5.2, -12.4), (8.0, -11.2), (8.7, -9.5)]), ivoire)
        trait((7.7, -10.0), (6.1, -11.8), "#B99B79", 0.3)
        # Oreille éloignée, partiellement visible.
        remplir(poly([(8.4, -9.8), (8.0, -12.0), (9.5, -10.5)]), "#E8D9BD")
        disque(9.3, -9.45, 0.24, 0.24, noir)
        trait((10.4, -7.95), (11.4, -7.95), "#6E4430", 0.28)

        # Petite queue sombre à l'arrière.
        queue = QPainterPath(QPointF(-7.0, -2.0))
        queue.quadTo(-9.0, -0.8, -8.3, 1.4)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor(couleur_ombre), 0.65 if not lointaine else 0.4))
        painter.drawPath(queue)
        painter.setPen(Qt.PenStyle.NoPen)
        trait((-8.3, 1.3), (-8.8, 2.0), noir, 0.7 if not lointaine else 0.4)

        # Cornes en S, réservées aux mâles : deux arcs fins, annelés et recourbés.
        if male and not lointaine:
            for decalage, teinte, epaisseur in (
                ((0.0, 0.0), "#3B342B", 0.72),
                ((-1.25, 0.35), "#65513A", 0.52),
            ):
                dx, dy = decalage
                corne = QPainterPath(QPointF(8.4 + dx, -10.0 + dy))
                corne.cubicTo(
                    7.0 + dx,
                    -12.1 + dy,
                    6.5 + dx,
                    -14.1 + dy,
                    7.8 + dx,
                    -15.0 + dy,
                )
                corne.cubicTo(
                    9.5 + dx,
                    -16.2 + dy,
                    11.0 + dx,
                    -14.7 + dy,
                    10.7 + dx,
                    -12.8 + dy,
                )
                painter.setBrush(Qt.BrushStyle.NoBrush)
                painter.setPen(
                    QPen(
                        QColor(teinte),
                        epaisseur,
                        Qt.PenStyle.SolidLine,
                        Qt.PenCapStyle.RoundCap,
                    )
                )
                painter.drawPath(corne)
                painter.setPen(Qt.PenStyle.NoPen)
                # Segments courts pour suggérer les anneaux des cornes.
                for i in range(3):
                    y = -14.9 + i * 0.85 + dy
                    trait((7.55 + dx, y), (8.2 + dx, y + 0.15), "#A18A65", 0.24)

        painter.restore()

    painter.save()

    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        # 1.1 -- Ciel lumineux de la savane ------------------------------------
        painter.fillRect(
            QRectF(0, 0, 100, 100),
            degrade_y(0, 53, ciel_haut, "#C9D6C9", ciel_bas),
        )

        # Soleil bas, lumière chaude de fin d'après-midi.
        disque(78, 20, 6.5, 6.5, QColor(244, 202, 119, 150))
        disque(78, 20, 4.4, 4.4, "#F1D69D")

        # Nuages étirés très légers.
        for x, y, w in ((10, 17, 8), (40, 11, 6), (88, 34, 7)):
            disque(x, y, w * 0.55, 0.8, QColor(255, 249, 225, 85))
            disque(x + w * 0.38, y - 0.25, w * 0.38, 0.65, QColor(255, 249, 225, 70))

        # 1.2 -- Ligne d'horizon et savane lointaine ----------------------------
        remplir(
            poly(
                [
                    (0, 45),
                    (11, 42),
                    (22, 44),
                    (34, 40),
                    (46, 43),
                    (59, 40),
                    (72, 43),
                    (84, 40),
                    (100, 44),
                    (100, 66),
                    (0, 66),
                ]
            ),
            degrade_y(40, 66, "#9E9B56", "#A9A050", "#A18C49"),
        )

        # Bandes d'herbes et reliefs très doux au loin.
        remplir(
            poly(
                [
                    (0, 50),
                    (17, 47),
                    (32, 49),
                    (47, 46),
                    (63, 49),
                    (81, 46),
                    (100, 49),
                    (100, 61),
                    (0, 61),
                ]
            ),
            "#8E9550",
        )
        remplir(
            poly(
                [
                    (0, 57),
                    (18, 54),
                    (36, 57),
                    (56, 53),
                    (77, 56),
                    (100, 53),
                    (100, 68),
                    (0, 68),
                ]
            ),
            "#A39B4D",
        )

        # Acacias espacés : silhouettes reconnaissables sans surcharger la scène.
        acacia(12, 49, 0.62, "#63734A")
        acacia(89, 49, 0.78, "#596A43")
        acacia(33, 47, 0.35, "#68764B")
        acacia(69, 46, 0.42, "#68764B")

        # 1.3 -- Plaine herbeuse et chemin de migration -------------------------
        remplir(
            poly(
                [
                    (0, 60),
                    (18, 57),
                    (35, 60),
                    (52, 56),
                    (70, 59),
                    (86, 56),
                    (100, 59),
                    (100, 100),
                    (0, 100),
                ]
            ),
            degrade_y(57, 100, "#9F9A4B", "#9C9140", "#796F38"),
        )

        # Quelques nappes de végétation pour donner de la texture à la plaine.
        for _ in range(95):
            x = hasard.uniform(0, 100)
            y = hasard.uniform(58, 100)
            r = hasard.uniform(0.35, 1.25)
            couleur = hasard.choice(("#8A9143", "#B3A64D", "#718044", "#C0AD58"))
            disque(x, y, r * 1.6, r * 0.48, QColor(couleur))

        # 1.4 -- Troupeau en migration, dans la profondeur ----------------------
        # Les animaux diminuent progressivement en taille vers le point de fuite.
        troupeau = [
            (48, 49.5, 0.20, 1, False),
            (53, 50.2, 0.22, -1, False),
            (43, 51.4, 0.23, 1, False),
            (58, 52.0, 0.25, -1, True),
            (50, 53.0, 0.26, 1, False),
            (38, 54.0, 0.27, -1, False),
            (64, 54.7, 0.29, 1, False),
            (46, 56.0, 0.30, 1, True),
            (55, 57.0, 0.32, -1, False),
            (31, 57.8, 0.33, 1, False),
            (70, 58.2, 0.34, -1, False),
            (40, 59.4, 0.35, -1, True),
            (60, 60.0, 0.37, 1, False),
            (24, 61.0, 0.39, 1, False),
            (77, 61.7, 0.40, -1, False),
            (49, 62.4, 0.42, 1, True),
            (34, 63.5, 0.43, -1, False),
            (66, 64.0, 0.45, 1, False),
        ]
        for x, y, s, sens, male in troupeau:
            antilope(x, y, s, sens, male=male, lointaine=True)

        # 1.5 -- Herbes du premier plan, derrière les animaux -------------------
        for x, y, s in (
            (4, 91, 1.2),
            (11, 86, 0.9),
            (17, 95, 1.25),
            (86, 94, 1.1),
            (94, 87, 0.95),
            (99, 96, 1.15),
            (7, 72, 0.55),
            (94, 73, 0.6),
        ):
            touffe_herbe(x, y, s, hasard.choice(("#52633A", "#687642", "#9A9145")))

        # 1.6 -- Trois cobs au premier plan -------------------------------------
        # Une femelle à gauche et deux mâles à cornes en S : le troupeau est
        # identifiable sans transformer l'icône en accumulation de silhouettes.
        antilope(25.0, 82.4, 0.82, orientation=1, male=False)
        antilope(77.0, 84.4, 0.76, orientation=-1, male=True)
        antilope(51.5, 78.1, 1.28, orientation=1, male=True)

        # 1.7 -- Herbes hautes au premier plan, partiellement devant les sabots -
        for x, y, s in (
            (15, 91, 1.1),
            (21, 95, 1.25),
            (37, 94, 1.0),
            (43, 96, 1.0),
            (61, 95, 1.15),
            (69, 92, 0.9),
            (82, 94, 1.2),
            (91, 96, 1.0),
        ):
            touffe_herbe(x, y, s, "#53653A")

        # Brins dorés isolés pour relier les plans et rappeler la savane sèche.
        for x, y in ((5, 97), (31, 89), (58, 91), (73, 98), (96, 91)):
            trait((x, y), (x - 0.7, y - 3.0), "#C1AE59", 0.42)
            trait((x, y), (x + 1.0, y - 2.5), "#D0B966", 0.38)

    finally:
        painter.restore()
