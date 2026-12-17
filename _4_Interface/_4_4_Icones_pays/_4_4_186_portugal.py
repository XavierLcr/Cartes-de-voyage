################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.186 – Portugal (Palais national da Pena, Sintra)                         #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPainterPath, QPen, QPolygonF

# 1 -- Fonction de création du dessin ------------------------------------------


def draw_portugal_icon(painter: QPainter, centre: QPointF, taille: float):

    painter.save()

    try:

        # Transformation vers un espace de dessin de 100 x 100
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)

        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Palette du palais (lumière venant du haut-gauche)
        pierre = QColor("#D8C9B2")
        pierre_claire = QColor("#F0E3CC")
        pierre_ombre = QColor("#A99B89")
        jaune = QColor("#E8B83F")
        jaune_clair = QColor("#F4D36D")
        jaune_ombre = QColor("#C58D2D")
        rouge = QColor("#B9473B")
        rouge_clair = QColor("#D96855")
        mauve = QColor("#9B91A9")
        mauve_clair = QColor("#C1B4C7")
        bleu_toit = QColor("#566B78")
        bleu_vitre = QColor("#5E9BA7")
        fond_vitre = QColor("#344C56")
        vert = QColor("#537D58")
        vert_clair = QColor("#77966A")
        vert_drapeau = QColor("#4E7C45")

        trait = QColor("#665D56")

        contour = QPen(
            trait,
            0.7,
            Qt.PenStyle.SolidLine,
            Qt.PenCapStyle.RoundCap,
            Qt.PenJoinStyle.RoundJoin,
        )

        # Fonctions géométriques locales

        def polygone(points, couleur, pen=None, largeur=0.7):
            painter.setBrush(couleur)
            if pen is None:
                painter.setPen(Qt.PenStyle.NoPen)
            else:
                painter.setPen(
                    QPen(
                        pen,
                        largeur,
                        Qt.PenStyle.SolidLine,
                        Qt.PenCapStyle.RoundCap,
                        Qt.PenJoinStyle.RoundJoin,
                    )
                )
            painter.drawPolygon(QPolygonF([QPointF(x, y) for x, y in points]))

        def fenetre_arquee(x, y, largeur, hauteur, couleur_fond):
            # Fenêtre à arc plein cintre, meneau central
            chemin = QPainterPath()
            chemin.moveTo(x, y + hauteur)
            chemin.lineTo(x, y + largeur / 2)
            chemin.arcTo(QRectF(x, y, largeur, largeur), 180, 180)
            chemin.lineTo(x + largeur, y + hauteur)
            chemin.closeSubpath()

            painter.setBrush(couleur_fond)
            painter.setPen(QPen(trait, 0.55))
            painter.drawPath(chemin)

            painter.setPen(QPen(pierre_claire, 0.6))
            painter.drawLine(
                QPointF(x + largeur / 2, y + largeur / 2 + 1),
                QPointF(x + largeur / 2, y + hauteur - 0.5),
            )

        def fenetre_ogivale(x, y, largeur, hauteur, couleur_fond, couleur_meneau):
            # Baie en arc brisé mauresque
            chemin = QPainterPath()
            chemin.moveTo(x, y + hauteur)
            chemin.lineTo(x, y + hauteur * 0.45)
            chemin.quadTo(
                x + largeur / 2, y - hauteur * 0.18, x + largeur, y + hauteur * 0.45
            )
            chemin.lineTo(x + largeur, y + hauteur)
            chemin.closeSubpath()

            painter.setBrush(couleur_fond)
            painter.setPen(QPen(trait, 0.55))
            painter.drawPath(chemin)

            painter.setPen(QPen(couleur_meneau, 0.7))
            painter.drawLine(
                QPointF(x + largeur / 2, y + hauteur * 0.14),
                QPointF(x + largeur / 2, y + hauteur - 0.5),
            )

        def crenelures(x, y, largeur, couleur):
            # Chemin de ronde avec merlons
            painter.setBrush(couleur)
            painter.setPen(QPen(trait, 0.4))
            painter.drawRect(QRectF(x, y + 2, largeur, 3))

            nombre = max(2, int(largeur // 5))
            pas = largeur / nombre

            for i in range(nombre):
                painter.drawRect(QRectF(x + i * pas + 0.4, y, pas * 0.55, 4))

        def coupole(x, y_base, largeur, sommet, couleur):
            # Dôme bulbeux tracé en deux cubiques
            chute = (y_base - sommet) * 0.62

            chemin = QPainterPath()
            chemin.moveTo(x, y_base)
            chemin.cubicTo(
                x - largeur * 0.04,
                y_base - chute,
                x + largeur * 0.18,
                sommet,
                x + largeur / 2,
                sommet,
            )
            chemin.cubicTo(
                x + largeur * 0.82,
                sommet,
                x + largeur * 1.04,
                y_base - chute,
                x + largeur,
                y_base,
            )
            chemin.closeSubpath()

            painter.setBrush(couleur)
            painter.setPen(QPen(trait, 0.65))
            painter.drawPath(chemin)

        def tour_cylindrique(x, y, largeur, hauteur, couleur, couleur_coupole):
            base_coupole = y + 6
            sommet = y - hauteur * 0.16

            # Corps de la tour (arêtes supérieures arrondies uniquement)
            corps = QPainterPath()
            corps.moveTo(x, y + hauteur)
            corps.lineTo(x, base_coupole + largeur * 0.22)
            corps.quadTo(x, base_coupole, x + largeur * 0.22, base_coupole)
            corps.lineTo(x + largeur * 0.78, base_coupole)
            corps.quadTo(
                x + largeur, base_coupole, x + largeur, base_coupole + largeur * 0.22
            )
            corps.lineTo(x + largeur, y + hauteur)
            corps.closeSubpath()

            painter.setBrush(couleur)
            painter.setPen(QPen(trait, 0.65))
            painter.drawPath(corps)

            # Bandeau de pierre sous la coupole
            painter.setBrush(pierre_claire)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawRect(QRectF(x - 1, base_coupole - 2, largeur + 2, 2))

            # Coupole et ornement sommital
            coupole(x - 1, base_coupole, largeur + 2, sommet, couleur_coupole)

            painter.setPen(QPen(jaune_ombre, 0.9))
            painter.drawLine(
                QPointF(x + largeur / 2, sommet),
                QPointF(x + largeur / 2, sommet - 2.5),
            )
            painter.setBrush(jaune_clair)
            painter.setPen(QPen(jaune_ombre, 0.4))
            painter.drawEllipse(QRectF(x + largeur / 2 - 1, sommet - 4.4, 2, 2))

        def buisson(x, y, r):
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(vert)
            painter.drawEllipse(QRectF(x - r / 2, y - r / 2, r, r))
            painter.setBrush(vert_clair)
            painter.drawEllipse(QRectF(x - r / 3, y - r * 0.55, r * 0.55, r * 0.55))

        # ----------------------------------------------------------------------
        # 2 -- Paysage de fond : Serra de Sintra
        # ----------------------------------------------------------------------

        polygone(
            [
                (0, 74),
                (10, 66),
                (20, 71),
                (32, 64),
                (44, 70),
                (58, 63),
                (70, 70),
                (84, 64),
                (94, 69),
                (100, 66),
                (100, 100),
                (0, 100),
            ],
            vert,
        )

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(vert_clair)
        for x, y, r in [(4, 80, 8), (13, 83, 7), (24, 79, 8), (85, 79, 9), (95, 77, 8)]:
            painter.drawEllipse(QRectF(x - r / 2, y - r / 2, r, r))

        # ----------------------------------------------------------------------
        # 3 -- Aile mauve du monastère (arrière-plan, à gauche)
        # ----------------------------------------------------------------------

        # Corps du bâtiment
        polygone([(4, 40), (32, 40), (32, 74), (4, 76)], mauve, trait)

        # Bande de toiture éclairée
        polygone([(3.5, 41), (9, 33), (27, 33), (32.5, 41)], mauve_clair, trait)

        # Bandeau de pierre et décor de façade
        painter.setPen(QPen(pierre_claire, 1.2))
        painter.drawLine(QPointF(6, 47), QPointF(30, 47))
        painter.setPen(QPen(pierre_claire, 0.8))
        painter.drawLine(QPointF(6, 68), QPointF(30, 68))

        # Baies ogivales du monastère
        for x in (8.5, 16.5, 24.5):
            fenetre_ogivale(x, 52, 5, 13, bleu_toit, pierre_claire)

        # Deux tourelles mauves à coupole jaune
        tour_cylindrique(4.5, 19, 11, 27, mauve_clair, jaune)
        tour_cylindrique(21.5, 22, 9, 24, mauve_clair, jaune)

        fenetre_arquee(8, 31, 3.5, 7, bleu_toit)
        fenetre_arquee(24, 33, 3, 6, bleu_toit)

        # ----------------------------------------------------------------------
        # 4 -- Grande tour jaune à dôme bleu-gris
        # ----------------------------------------------------------------------

        # Corps de la tour
        corps = QPainterPath()
        corps.moveTo(33, 76)
        corps.lineTo(33, 36)
        corps.quadTo(33, 30, 39, 30)
        corps.lineTo(45, 30)
        corps.quadTo(52, 30, 52, 36)
        corps.lineTo(52, 76)
        corps.closeSubpath()

        painter.setBrush(jaune)
        painter.setPen(QPen(trait, 0.8))
        painter.drawPath(corps)

        # Ombre latérale droite
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(jaune_ombre)
        painter.drawRect(QRectF(47.5, 34, 4, 42))

        # Bandeaux de pierre
        painter.setPen(QPen(pierre_claire, 1.4))
        painter.drawLine(QPointF(33.5, 44), QPointF(51.5, 44))
        painter.drawLine(QPointF(33.5, 62), QPointF(51.5, 62))

        # Fenêtres jumelles
        fenetre_arquee(36.5, 48, 4.5, 11, bleu_toit)
        fenetre_arquee(43.5, 48, 4.5, 11, bleu_toit)

        # Dôme bulbeux
        coupole(31.5, 30, 21, 15.5, bleu_toit)

        # Mât, drapeau portugais et boule sommitale
        painter.setPen(QPen(jaune_ombre, 0.9))
        painter.drawLine(QPointF(42.5, 15.5), QPointF(42.5, 5))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(vert_drapeau)
        painter.drawRect(QRectF(42.5, 5, 3.2, 4.2))
        painter.setBrush(rouge_clair)
        painter.drawRect(QRectF(45.7, 5, 3.4, 4.2))
        painter.setBrush(jaune_clair)
        painter.setPen(QPen(jaune_ombre, 0.5))
        painter.drawEllipse(QRectF(41.5, 11.4, 2, 2))

        # ----------------------------------------------------------------------
        # 5 -- Tour rouge de l'horloge
        # ----------------------------------------------------------------------

        # Corps principal
        polygone([(52, 18), (68, 18), (70, 76), (51, 76)], rouge, trait)

        # Facette éclairée
        polygone([(52, 18), (60, 18), (59, 75), (51, 76)], rouge_clair)

        # Couronnement crénelé
        crenelures(52.5, 14, 16, rouge)

        # Horloge
        painter.setBrush(pierre_claire)
        painter.setPen(QPen(trait, 0.65))
        painter.drawEllipse(QRectF(57.6, 23.6, 6.8, 6.8))

        painter.setPen(QPen(trait, 0.7))
        painter.drawLine(QPointF(61, 27), QPointF(61, 25))
        painter.drawLine(QPointF(61, 27), QPointF(62.8, 27.8))

        # Baies hautes et basses
        fenetre_ogivale(56.5, 35, 5, 10, pierre_claire, bleu_toit)
        fenetre_ogivale(62.5, 35, 4, 10, pierre_claire, bleu_toit)
        fenetre_arquee(56.5, 52, 4.5, 10, bleu_vitre)
        fenetre_arquee(62.3, 52, 3.6, 10, bleu_vitre)

        # Pinacles d'angle
        for x in (51.5, 66.5):
            painter.setBrush(rouge_clair)
            painter.setPen(QPen(trait, 0.5))
            painter.drawRect(QRectF(x, 12, 3.6, 8))

            polygone(
                [(x - 0.8, 12), (x + 1.8, 6), (x + 4.4, 12)],
                pierre_claire,
                trait,
                0.4,
            )

        # ----------------------------------------------------------------------
        # 6 -- Aile jaune à droite et tourelle rouge
        # ----------------------------------------------------------------------

        # Tourelle rouge (derrière l'aile)
        polygone([(87, 30), (95, 30), (95, 48), (87, 48)], rouge, trait)
        crenelures(86.5, 26, 9, rouge)
        fenetre_arquee(89.8, 34, 3, 7, bleu_toit)

        # Corps de l'aile
        polygone([(66, 46), (92, 44), (96, 52), (96, 76), (66, 78)], jaune, trait)

        # Bande supérieure éclairée
        polygone([(66, 46), (92, 44), (95.4, 50), (66, 52)], jaune_clair, trait)

        # Triple arcade mauresque
        for x in (70, 78, 86):
            fenetre_ogivale(x, 56, 5.5, 14, bleu_toit, pierre_claire)

        # ----------------------------------------------------------------------
        # 7 -- Muraille défensive au premier plan
        # ----------------------------------------------------------------------

        # Mur de pierre
        polygone(
            [
                (3, 73),
                (24, 71),
                (46, 73),
                (66, 70),
                (84, 72),
                (98, 70),
                (99, 90),
                (4, 93),
            ],
            pierre,
            trait,
        )

        # Bande d'ombre
        polygone([(5, 85), (98, 81), (98, 87), (5, 91)], pierre_ombre)

        # Crénelage
        crenelures(4, 68, 94, pierre_claire)

        # Grand portail en arc outrepassé
        portail = QPainterPath()
        portail.moveTo(58, 90)
        portail.lineTo(58, 82)
        portail.quadTo(65, 68, 72, 82)
        portail.lineTo(72, 90)
        portail.closeSubpath()

        painter.setBrush(bleu_toit)
        painter.setPen(QPen(pierre_ombre, 1))
        painter.drawPath(portail)

        interieur = QPainterPath()
        interieur.moveTo(60, 90)
        interieur.lineTo(60, 82)
        interieur.quadTo(65, 71, 70, 82)
        interieur.lineTo(70, 90)
        interieur.closeSubpath()

        painter.setBrush(fond_vitre)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawPath(interieur)

        # Clé de voûte
        painter.setBrush(pierre_claire)
        painter.setPen(QPen(pierre_ombre, 0.4))
        painter.drawEllipse(QRectF(63.4, 72.6, 3.2, 3.2))

        # Pierres de parement
        painter.setPen(QPen(pierre_ombre, 0.55))
        for x, y in [
            (12, 77),
            (23, 81),
            (38, 78),
            (48, 83),
            (80, 79),
            (90, 77),
            (94, 83),
        ]:
            painter.drawLine(QPointF(x, y), QPointF(x + 5, y - 0.5))

        # ----------------------------------------------------------------------
        # 8 -- Végétation au pied des murailles
        # ----------------------------------------------------------------------

        for x, y, r in [
            (4, 91, 9),
            (16, 93, 8),
            (33, 91, 7),
            (48, 94, 9),
            (76, 95, 9),
            (92, 93, 10),
            (99, 90, 8),
        ]:
            buisson(x, y, r)

    finally:
        painter.restore()
