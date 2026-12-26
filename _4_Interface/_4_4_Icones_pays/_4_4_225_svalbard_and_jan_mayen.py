################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.225 – Svalbard et Jan Mayen                                              #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QBrush,
    QColor,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPolygonF,
    QRadialGradient,
)

# 1 -- Fonction de création du dessin ------------------------------------------


def draw_svalbard_and_jan_mayen_icon(painter: QPainter, centre: QPointF, taille: float):
    """Maisons arctiques enneigées sous l'aurore boréale, avec un ours polaire."""

    painter.save()

    try:

        # Lissage des contours
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        # Mise à l'échelle
        facteur = taille / 100
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(facteur, facteur)

        # Palette de couleurs
        ciel_haut = QColor("#41647A")
        ciel_milieu = QColor("#7FA0B2")
        ciel_bas = QColor("#CBDCDD")
        montagne = QColor("#8299A6")
        montagne_foncee = QColor("#657F8C")
        montagne_lointaine = QColor("#9DB1BB")
        neige = QColor("#F4F1E8")
        neige_bas = QColor("#E9EDE6")
        neige_ombre = QColor("#D8E1E0")
        rouge = QColor("#B96859")
        rouge_fonce = QColor("#8A4A40")
        jaune = QColor("#D5AD65")
        jaune_fonce = QColor("#B08A4E")
        bleu = QColor("#638A9B")
        bleu_fonce = QColor("#4E7285")
        bois = QColor("#745C4B")
        fenetre = QColor("#E8D59D")
        fenetre_claire = QColor("#F0E2B4")
        lumiere = QColor("#F5D99A")
        ombre = QColor("#A6B7B8")
        drapeau_rouge = QColor("#C0544A")
        drapeau_bleu = QColor("#3F6478")
        blanc_ours = QColor("#FBF9F4")

        # Fonctions de dessin
        def alpha(hexa: str, opacite: int) -> QColor:
            couleur = QColor(hexa)
            couleur.setAlpha(opacite)
            return couleur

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

        def trait(x1, y1, x2, y2, couleur, largeur):
            stylo = QPen(couleur)
            stylo.setWidthF(largeur)
            stylo.setCapStyle(Qt.PenCapStyle.RoundCap)
            painter.setPen(stylo)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawLine(QPointF(x1, y1), QPointF(x2, y2))

        def lueur(x, y, rayon, hexa, opacite):
            degrade = QRadialGradient(QPointF(x, y), rayon)
            degrade.setColorAt(0.0, alpha(hexa, opacite))
            degrade.setColorAt(1.0, alpha(hexa, 0))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QBrush(degrade))
            painter.drawEllipse(QRectF(x - rayon, y - rayon, 2 * rayon, 2 * rayon))

        def stalactite(x, y, longueur):
            polygone(
                [(x, y), (x + 0.9, y), (x + 0.45, y + longueur)],
                alpha("#DDE6E4", 220),
            )

        def bande_aurora(points, hexa, epaisseur, opacite):
            stylo = QPen(alpha(hexa, opacite))
            stylo.setWidthF(epaisseur)
            stylo.setCapStyle(Qt.PenCapStyle.RoundCap)
            stylo.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
            painter.setPen(stylo)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            chemin = QPainterPath(QPointF(points[0][0], points[0][1]))
            for i in range(1, len(points) - 1):
                xm = (points[i][0] + points[i + 1][0]) / 2
                ym = (points[i][1] + points[i + 1][1]) / 2
                chemin.quadTo(QPointF(points[i][0], points[i][1]), QPointF(xm, ym))
            chemin.lineTo(QPointF(points[-1][0], points[-1][1]))
            painter.drawPath(chemin)

        # 1. -- Ciel crépusculaire --------------------------------------------

        degrade_ciel = QLinearGradient(0, 0, 0, 100)
        degrade_ciel.setColorAt(0.0, ciel_haut)
        degrade_ciel.setColorAt(0.55, ciel_milieu)
        degrade_ciel.setColorAt(1.0, ciel_bas)
        rectangle(0, 0, 100, 100, QBrush(degrade_ciel))

        # Étoiles
        for x, y, r, a in [
            (6, 8, 0.7, 170),
            (14, 16, 0.5, 120),
            (23, 6, 0.8, 190),
            (31, 13, 0.5, 110),
            (39, 5, 0.6, 150),
            (47, 11, 0.7, 130),
            (55, 4, 0.5, 120),
            (63, 9, 0.8, 170),
            (71, 4, 0.5, 110),
            (79, 8, 0.6, 130),
            (88, 5, 0.7, 160),
            (95, 12, 0.5, 120),
            (11, 24, 0.5, 90),
            (27, 20, 0.6, 100),
            (43, 18, 0.5, 90),
            (59, 19, 0.6, 100),
            (75, 17, 0.5, 90),
            (91, 20, 0.5, 90),
        ]:
            ellipse(x, y, r, r, alpha("#FFFFFF", a))

        # Soleil de minuit pâle
        lueur(81, 22, 12, "#E9E1C9", 90)
        ellipse(79.5, 20.5, 8, 8, QColor("#EFE7CF"))

        # 2. -- Aurore boréale --------------------------------------------------

        bande_aurora(
            [(0, 26), (14, 20), (30, 24), (46, 15), (62, 21), (80, 12), (100, 18)],
            "#7CC9A3",
            5.5,
            34,
        )
        bande_aurora(
            [(0, 26), (14, 20), (30, 24), (46, 15), (62, 21), (80, 12), (100, 18)],
            "#7CC9A3",
            2.2,
            55,
        )
        bande_aurora(
            [(0, 38), (18, 32), (36, 36), (54, 28), (74, 33), (92, 26), (100, 28)],
            "#8FD0C6",
            3.5,
            26,
        )

        # Rideaux verticaux de l'aurore
        for x, y, longueur in [
            (18, 20, 6),
            (34, 23, 7),
            (50, 15, 8),
            (66, 20, 6),
            (82, 12, 7),
            (94, 17, 5),
        ]:
            trait(x, y, x - 1.5, y + longueur, alpha("#7CC9A3", 45), 1.4)

        # Pétrels
        trait(24, 14, 26, 13, alpha("#4E6B7A", 160), 0.6)
        trait(26, 13, 28, 14, alpha("#4E6B7A", 160), 0.6)
        trait(31, 10, 33, 9, alpha("#4E6B7A", 140), 0.6)
        trait(33, 9, 35, 10, alpha("#4E6B7A", 140), 0.6)

        # 3. -- Montagnes enneigées --------------------------------------------

        # Chaîne lointaine (perspective atmosphérique)
        polygone(
            [
                (0, 48),
                (9, 40),
                (17, 45),
                (26, 34),
                (34, 43),
                (46, 36),
                (58, 31),
                (66, 40),
                (78, 33),
                (86, 44),
                (90, 35),
                (100, 41),
                (100, 72),
                (0, 72),
            ],
            montagne_lointaine,
        )
        polygone([(24, 36), (26, 34), (28, 36.5)], alpha("#F4F1E8", 160))
        polygone([(56.5, 33), (58, 31), (60, 33.5)], alpha("#F4F1E8", 160))
        polygone([(88.5, 37), (90, 35), (92, 37.5)], alpha("#F4F1E8", 160))

        # Chaîne principale
        polygone(
            [
                (0, 54),
                (12, 35),
                (22, 43),
                (39, 13),
                (54, 39),
                (69, 21),
                (86, 46),
                (100, 31),
                (100, 78),
                (0, 78),
            ],
            montagne,
        )

        # Versants exposés à l'ombre
        polygone([(39, 13), (54, 39), (45, 39)], montagne_foncee)
        polygone([(69, 21), (86, 46), (75, 46)], montagne_foncee)
        polygone([(100, 31), (92, 41), (100, 48)], montagne_foncee)
        polygone([(12, 35), (22, 43), (14, 43)], montagne_foncee)

        # Lignes de crête
        trait(29, 31, 34, 22, alpha("#6E8794", 90), 0.6)
        trait(71, 25, 75, 32, alpha("#6E8794", 90), 0.6)

        # Neige sur les sommets
        polygone([(32, 27), (39, 13), (47, 27), (43, 24), (40, 28), (36, 23)], neige)
        polygone([(64, 30), (69, 21), (75, 31), (71, 28), (68, 32), (66, 27)], neige)
        polygone([(95, 38), (100, 31), (100, 42), (97, 39)], neige)
        polygone([(9, 41), (12, 35), (16, 41), (13, 39), (11, 42)], neige)

        # Glacier descendant du col
        polygone([(51, 36), (57, 37), (63, 56), (58, 66), (48, 65), (45, 52)], neige)
        trait(50, 45, 58, 45.5, alpha("#657F8C", 100), 0.7)
        trait(48, 52, 60, 52.5, alpha("#657F8C", 100), 0.7)
        trait(47, 59, 57, 59.5, alpha("#657F8C", 100), 0.7)

        # 4. -- Neige au sol ----------------------------------------------------

        degrade_sol = QLinearGradient(0, 62, 0, 100)
        degrade_sol.setColorAt(0.0, neige)
        degrade_sol.setColorAt(1.0, neige_bas)
        polygone(
            [
                (0, 68),
                (20, 64),
                (40, 69),
                (62, 63),
                (82, 67),
                (100, 62),
                (100, 100),
                (0, 100),
            ],
            QBrush(degrade_sol),
        )

        # Ombres dans la neige
        polygone(
            [(0, 85), (30, 79), (52, 83), (75, 77), (100, 82), (100, 100), (0, 100)],
            neige_ombre,
        )

        # Trace de traîneau
        stylo_trace = QPen(alpha("#A6B7B8", 190))
        stylo_trace.setWidthF(0.8)
        stylo_trace.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(stylo_trace)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        trace = QPainterPath(QPointF(12, 93))
        trace.cubicTo(QPointF(30, 88), QPointF(45, 94), QPointF(62, 89))
        trace.cubicTo(QPointF(72, 86.5), QPointF(80, 87), QPointF(88, 85.5))
        painter.drawPath(trace)
        trace.translate(0, 1.6)
        painter.drawPath(trace)

        # 5. -- Pilotis des maisons --------------------------------------------

        # Maison de gauche
        for x in (13, 19, 25):
            rectangle(x, 68, 2, 13, bois)

        # Maison centrale
        for x in (40, 47, 54):
            rectangle(x, 65, 2, 16, bois)

        # Maison de droite
        for x in (69, 76, 83):
            rectangle(x, 70, 2, 12, bois)

        # 6. -- Maison de gauche : rouge ---------------------------------------

        # Corps et texture de planches
        rectangle(10, 53, 21, 17, rouge)
        rectangle(26, 53, 5, 17, alpha("#8A4A40", 110))
        for y in (56.5, 60, 63.5, 67):
            trait(10, y, 31, y, alpha("#8A4A40", 110), 0.5)

        # Toit enneigé avec débord
        polygone([(8, 54), (20, 43), (33, 54)], bois)
        polygone(
            [
                (6.8, 55.4),
                (20, 42.2),
                (34.2, 55.4),
                (31.6, 54.4),
                (20, 46.2),
                (9.4, 55.6),
            ],
            neige,
        )
        for x, longueur in [(9.5, 2.2), (14, 1.4), (28, 1.8), (32, 1.2)]:
            stalactite(x, 54.4, longueur)

        # Fenêtres chaudes
        lueur(16.5, 61, 6.5, "#F5D99A", 70)
        lueur(24.5, 61, 6.5, "#F5D99A", 70)
        rectangle(13.5, 57.5, 6, 7, rouge_fonce)
        rectangle(14, 58, 5, 6, fenetre)
        rectangle(14, 58, 5, 3, fenetre_claire)
        trait(16.5, 58, 16.5, 64, rouge_fonce, 0.6)
        trait(14, 61, 19, 61, rouge_fonce, 0.6)
        rectangle(13.5, 57, 6, 1, neige)
        rectangle(13.5, 64, 6, 0.9, neige)
        rectangle(21.5, 57.5, 6, 7, rouge_fonce)
        rectangle(22, 58, 5, 6, fenetre)
        rectangle(22, 58, 5, 3, fenetre_claire)
        trait(24.5, 58, 24.5, 64, rouge_fonce, 0.6)
        trait(22, 61, 27, 61, rouge_fonce, 0.6)
        rectangle(21.5, 57, 6, 1, neige)
        rectangle(21.5, 64, 6, 0.9, neige)

        # Porte
        rectangle(18.6, 61.6, 4.8, 8.4, rouge_fonce)
        rectangle(19, 62, 4, 8, bois)
        ellipse(19.6, 66.2, 0.8, 0.8, lumiere)

        # 7. -- Maison centrale : jaune ---------------------------------------

        # Corps et texture de planches
        rectangle(36, 47, 25, 21, jaune)
        rectangle(57, 47, 4, 21, alpha("#B08A4E", 110))
        for y in (51, 55, 59, 63):
            trait(36, y, 61, y, alpha("#B08A4E", 110), 0.5)

        # Toit enneigé avec débord
        polygone([(33, 48), (48, 34), (64, 48)], bois)
        polygone(
            [
                (31.8, 49.4),
                (48, 33.2),
                (65.2, 49.4),
                (61.6, 48.4),
                (48, 37.4),
                (35.4, 49.6),
            ],
            neige,
        )
        for x, longueur in [(35.5, 2.4), (41, 1.5), (55, 1.5), (60.5, 2.4)]:
            stalactite(x, 48.4, longueur)

        # Fenêtre du pignon
        lueur(48, 44, 3.5, "#F5D99A", 60)
        ellipse(47.7, 42.7, 3, 3, jaune_fonce)
        ellipse(48.05, 43.05, 2.3, 2.3, fenetre)

        # Fenêtres chaudes avec croisillons
        lueur(43, 56, 7, "#F5D99A", 75)
        lueur(54, 56, 7, "#F5D99A", 75)
        rectangle(39.5, 51.5, 7, 9, jaune_fonce)
        rectangle(40, 52, 6, 8, fenetre)
        rectangle(40, 52, 6, 4, fenetre_claire)
        trait(43, 52, 43, 60, jaune_fonce, 0.7)
        trait(40, 56, 46, 56, jaune_fonce, 0.7)
        rectangle(39.5, 51, 7, 1, neige)
        rectangle(39.5, 60, 7, 1, neige)
        rectangle(50.5, 51.5, 7, 9, jaune_fonce)
        rectangle(51, 52, 6, 8, fenetre)
        rectangle(51, 52, 6, 4, fenetre_claire)
        trait(54, 52, 54, 60, jaune_fonce, 0.7)
        trait(51, 56, 57, 56, jaune_fonce, 0.7)
        rectangle(50.5, 51, 7, 1, neige)
        rectangle(50.5, 60, 7, 1, neige)

        # Porte et lanterne
        rectangle(45.5, 58.5, 6, 9.5, jaune_fonce)
        rectangle(46, 59, 5, 9, bois)
        ellipse(46.6, 63.5, 0.9, 0.9, lumiere)
        lueur(54, 61.5, 3.5, "#F5D99A", 80)
        trait(54, 58.8, 54, 60.2, bois, 0.5)
        rectangle(53.4, 60.2, 1.2, 1.6, lumiere)

        # Cheminée et fumée
        rectangle(54, 36, 4, 9, bois)
        rectangle(53, 35, 6, 2, neige)
        ellipse(56, 27, 4, 5, alpha("#DCE3E1", 210))
        ellipse(59, 21, 5, 5, alpha("#DCE3E1", 175))
        ellipse(63, 15, 6, 6, alpha("#DCE3E1", 140))

        # Drapeau norvégien
        trait(37.5, 46.5, 37.5, 38.5, bois, 0.7)
        rectangle(37.8, 38.5, 7, 4.4, drapeau_rouge)
        rectangle(39.7, 38.5, 1.9, 4.4, neige)
        rectangle(37.8, 39.75, 7, 1.9, neige)
        rectangle(40.2, 38.5, 1, 4.4, drapeau_bleu)
        rectangle(37.8, 40.2, 7, 1, drapeau_bleu)

        # 8. -- Maison de droite : bleu ----------------------------------------

        # Corps et texture de planches
        rectangle(67, 57, 22, 16, bleu)
        rectangle(84, 57, 5, 16, alpha("#4E7285", 110))
        for y in (60.5, 64, 67.5):
            trait(67, y, 89, y, alpha("#4E7285", 110), 0.5)

        # Toit enneigé avec débord
        polygone([(64, 58), (78, 46), (92, 58)], bois)
        polygone(
            [
                (62.8, 59.4),
                (78, 44.2),
                (93.2, 59.4),
                (89.6, 58.4),
                (78, 49.4),
                (66.4, 59.6),
            ],
            neige,
        )
        for x, longueur in [(66.5, 1.8), (72, 1.2), (84, 1.8), (89.5, 1.4)]:
            stalactite(x, 58.4, longueur)

        # Fenêtres chaudes
        lueur(73.5, 64, 6.5, "#F5D99A", 70)
        lueur(83.5, 64, 6.5, "#F5D99A", 70)
        rectangle(70.5, 60.5, 6, 7, bleu_fonce)
        rectangle(71, 61, 5, 6, fenetre)
        rectangle(71, 61, 5, 3, fenetre_claire)
        trait(73.5, 61, 73.5, 67, bleu_fonce, 0.6)
        trait(71, 64, 76, 64, bleu_fonce, 0.6)
        rectangle(70.5, 60, 6, 1, neige)
        rectangle(70.5, 67, 6, 0.9, neige)
        rectangle(80.5, 60.5, 6, 7, bleu_fonce)
        rectangle(81, 61, 5, 6, fenetre)
        rectangle(81, 61, 5, 3, fenetre_claire)
        trait(83.5, 61, 83.5, 67, bleu_fonce, 0.6)
        trait(81, 64, 86, 64, bleu_fonce, 0.6)
        rectangle(80.5, 60, 6, 1, neige)
        rectangle(80.5, 67, 6, 0.9, neige)

        # Porte
        rectangle(77.6, 65.6, 4.8, 7.4, bleu_fonce)
        rectangle(78, 66, 4, 7, bois)
        ellipse(78.6, 69.5, 0.8, 0.8, lumiere)

        # 9. -- Neige accumulée et détails arctiques ---------------------------

        # Accumulations au pied des maisons
        ellipse(7, 77, 29, 6, neige)
        ellipse(33, 78, 34, 7, neige)
        ellipse(64, 79, 29, 6, neige)
        ellipse(12, 76, 16, 2.5, alpha("#FFFFFF", 90))
        ellipse(40, 77, 18, 3, alpha("#FFFFFF", 90))
        ellipse(70, 78, 15, 2.5, alpha("#FFFFFF", 90))

        # Rochers coiffés de neige
        ellipse(3, 83, 7, 4, montagne_foncee)
        ellipse(3.5, 82.6, 5, 1.5, neige)
        ellipse(91, 84, 6, 4, montagne_foncee)
        ellipse(91.5, 83.6, 4.5, 1.5, neige)

        # Ours polaire au loin
        ellipse(3.5, 90, 8.5, 1.5, alpha("#A6B7B8", 130))
        rectangle(4.5, 89.8, 1, 1.8, blanc_ours)
        rectangle(6.8, 90, 1, 1.6, blanc_ours)
        rectangle(9.2, 89.8, 1, 1.8, blanc_ours)
        ellipse(3.2, 87.4, 1.3, 1.3, blanc_ours)
        ellipse(3.5, 86.8, 7.5, 3.6, blanc_ours)
        ellipse(11.3, 85.1, 0.7, 0.7, blanc_ours)
        ellipse(12.3, 85.4, 0.7, 0.7, blanc_ours)
        ellipse(10.4, 85.6, 2.6, 2.4, blanc_ours)

        # Poudre de neige scintillante
        for x, y, r in [
            (18, 88, 0.5),
            (27, 92, 0.4),
            (44, 86, 0.5),
            (52, 93, 0.4),
            (70, 90, 0.5),
            (85, 94, 0.4),
            (36, 96, 0.4),
            (60, 87, 0.4),
            (78, 84, 0.4),
            (8, 95, 0.5),
        ]:
            ellipse(x, y, r, r, alpha("#FFFFFF", 190))

    finally:
        painter.restore()
