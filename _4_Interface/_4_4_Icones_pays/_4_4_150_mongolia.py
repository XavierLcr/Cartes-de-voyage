################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.150 – Mongolie                                                           #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math
import random

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QLinearGradient, QPainter, QPainterPath, QPen

# 1 -- Fonction de création du dessin ------------------------------------------


def draw_mongolia_icon(
    painter: QPainter,
    centre: QPointF,
    taille: float,
):
    """Yourte, chevaux et steppe sous le grand ciel mongol (zone 100 x 100)."""

    hasard = random.Random(4150)  # dessin identique à chaque affichage

    def forme(depart, *segments):
        """Contour fermé : (x, y) = droite, (cx, cy, x, y) = courbe."""
        path = QPainterPath(QPointF(*depart))
        for s in segments:
            if len(s) == 2:
                path.lineTo(*s)
            elif len(s) == 4:
                path.quadTo(*s)
            else:
                path.cubicTo(*s)
        path.closeSubpath()
        return path

    def degrade(y1, y2, *couleurs):
        g = QLinearGradient(0, y1, 0, y2)
        for i, couleur in enumerate(couleurs):
            g.setColorAt(i / (len(couleurs) - 1), QColor(couleur))
        return g

    def degrade_x(x1, x2, *couleurs):
        g = QLinearGradient(x1, 0, x2, 0)
        for i, couleur in enumerate(couleurs):
            g.setColorAt(i / (len(couleurs) - 1), QColor(couleur))
        return g

    def remplir(path, couleur):
        brosse = QColor(couleur) if isinstance(couleur, str) else couleur
        painter.fillPath(path, brosse)

    def trait(x1, y1, x2, y2, couleur, epaisseur):
        pen = QPen(QColor(couleur), epaisseur)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        painter.drawLine(QPointF(x1, y1), QPointF(x2, y2))
        painter.setPen(Qt.PenStyle.NoPen)

    def disque(x, y, rx, ry, couleur):
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(couleur if isinstance(couleur, QColor) else QColor(couleur))
        painter.drawEllipse(QPointF(x, y), rx, ry)

    def arc_avant(cx, cy, rx, ry, couleur, epaisseur):
        """Moitié avant (basse) d'une ellipse : cercles de la yourte vus de haut."""
        path = QPainterPath()
        path.arcMoveTo(QRectF(cx - rx, cy - ry, 2 * rx, 2 * ry), 180)
        path.arcTo(QRectF(cx - rx, cy - ry, 2 * rx, 2 * ry), 180, 180)
        pen = QPen(QColor(couleur), epaisseur)
        pen.setCapStyle(Qt.PenCapStyle.FlatCap)
        painter.strokePath(path, pen)

    def nuage(x, y, s):
        for dx, dy, r in (
            (0, 0, 5),
            (5, -2.5, 6.5),
            (11, -0.5, 5.5),
            (6, 1.6, 7.5),
            (15, 1.2, 4),
        ):
            disque(x + dx * s, y + dy * s, r * s * 1.25, r * s * 0.7, "#FFFFFF")
            disque(
                x + dx * s,
                y + dy * s + r * s * 0.35,
                r * s * 1.1,
                r * s * 0.4,
                QColor(205, 222, 238, 140),
            )

    def cheval(x, sol, s, retourne, broute, robe, ombre, crins):
        """Cheval mongol trapu, vu de profil ; (x, sol) = sous le ventre."""
        painter.save()
        painter.translate(x, sol)
        painter.scale(-s if retourne else s, s)
        sombre = QColor(crins)
        sabot = QColor("#2A211C")

        # Ombre au sol
        disque(0, 0.4, 17, 1.6, QColor(50, 70, 30, 90))

        # Jambes éloignées (plus sombres), allongées pour un cheval moins trapu
        painter.save()
        painter.scale(1, 1.28)
        for pts in (
            ((3.6, -8.5), (6.4, -8.5), (6.2, -3.5), (6, -0.4), (4, -0.4), (4.2, -3.5)),
            (
                (-3.8, -9.5),
                (-0.8, -9.5),
                (-1.4, -3.8),
                (-1.2, -0.4),
                (-3.4, -0.4),
                (-3.2, -3.8),
            ),
        ):
            remplir(forme(pts[0], *pts[1:]), QColor(ombre).darker(125))
            remplir(
                forme(
                    (pts[3][0] - 0.1, -1.4),
                    (pts[3][0] + 2.3, -1.4),
                    (pts[3][0] + 2.3, -0.1),
                    (pts[3][0] - 0.1, -0.1),
                ),
                sabot,
            )
        painter.restore()

        # Corps, encolure et tête : relevés de 2,3 unités
        painter.save()
        painter.translate(0, -2.3)

        # Queue
        remplir(
            forme(
                (-12, -15),
                (-16.5, -14.5, -18.5, -9.5, -17.8, -3.5),
                (-16.5, -8, -14.5, -10.5, -11.5, -12),
            ),
            sombre,
        )

        # Corps
        corps = forme(
            (-12.5, -14),
            (-12.5, -19.2, -2, -18.8, 6, -17.6),
            (10.6, -17.4, 12.4, -13.5, 11.3, -9.6),
            (9.4, -6.4, 2, -6.2, -4.5, -6.8),
            (-10, -7.2, -13.5, -9.6, -12.5, -14),
        )
        remplir(
            corps,
            degrade(
                -19, -6, robe, QColor(robe).darker(112).name(), QColor(ombre).name()
            ),
        )
        # Reflet sur le dos
        remplir(
            forme(
                (-9.5, -16.4),
                (-3, -18.4, 4, -17.4, 7, -16.8),
                (2, -16.2, -4, -16.4, -9.5, -15.2),
            ),
            QColor(255, 255, 255, 55),
        )

        if not broute:
            # Encolure, tête dressée, crinière
            remplir(
                forme(
                    (4.5, -17.6),
                    (8, -21.8, 11, -25.8, 14, -27.6),
                    (16.8, -24.6),
                    (14.5, -21, 12.8, -16.5, 11.6, -10.6),
                ),
                robe,
            )
            remplir(
                forme(
                    (13, -28.4),
                    (17.6, -27.2),
                    (21.8, -22.4),
                    (21.2, -20.2),
                    (18.6, -20.4),
                    (15.4, -23.4),
                    (13.8, -25),
                ),
                ombre,
            )
            remplir(forme((13.2, -28.2), (12.9, -31.4), (15.4, -28.4)), ombre)
            remplir(
                forme(
                    (4.6, -17.8),
                    (7.6, -22.8, 11, -27.2, 14.2, -29),
                    (14.6, -26.6),
                    (12, -23.6, 9.4, -19.6, 7.2, -16.2),
                ),
                sombre,
            )
            disque(16.9, -25.2, 0.45, 0.45, "#1E1814")
            disque(21, -21.6, 0.3, 0.3, "#3A2A22")
        else:
            # Tête baissée vers l'herbe
            remplir(
                forme(
                    (5, -17.6),
                    (9, -19.4, 13.4, -14.6, 16.4, -8.4),
                    (13.8, -6.4),
                    (11.6, -10.4, 10, -13.4, 10.4, -11),
                ),
                robe,
            )
            remplir(
                forme(
                    (15.4, -9.8),
                    (18.8, -9.2),
                    (21.8, -3),
                    (20.4, -1),
                    (18.2, -2),
                    (15, -6.4),
                ),
                ombre,
            )
            remplir(forme((15.8, -9.6), (14.6, -12.4), (18.2, -9.4)), ombre)
            remplir(
                forme(
                    (4.8, -17.8),
                    (9, -20.4, 13.4, -16, 16.8, -9.2),
                    (14.6, -9.4),
                    (11.8, -13.6, 8.6, -16.6, 6.6, -16),
                ),
                sombre,
            )
            disque(18.2, -7.2, 0.45, 0.45, "#1E1814")

        painter.restore()

        # Jambes proches
        painter.save()
        painter.scale(1, 1.28)
        for pts, pied in (
            (
                (
                    (7.6, -9.4),
                    (10.8, -9.6),
                    (10.3, -3.6),
                    (10.5, -0.4),
                    (8, -0.4),
                    (8.2, -3.8),
                ),
                8,
            ),
            (
                (
                    (-10, -10.2),
                    (-5.6, -9.2),
                    (-6.8, -3.6),
                    (-6.2, -0.4),
                    (-8.8, -0.4),
                    (-9, -4.2),
                ),
                -8.8,
            ),
        ):
            remplir(forme(pts[0], *pts[1:]), robe)
            remplir(
                forme(
                    (pied - 0.2, -1.6),
                    (pied + 2.7, -1.6),
                    (pied + 2.7, -0.1),
                    (pied - 0.2, -0.1),
                ),
                sabot,
            )
        painter.restore()
        painter.restore()

    def yourte(cx, sol, s):
        """Yourte vue de trois quarts : mur cylindrique, toit conique, toono."""
        painter.save()
        painter.translate(cx, sol)
        painter.scale(s, s)
        rx, ry, haut = 20, 5, 16
        mur_haut = -haut

        # Ombre au sol
        disque(3, 1.2, 26, 5.4, QColor(60, 85, 40, 85))

        # Mur : feutre blanc, éclairé à gauche
        mur = QPainterPath(QPointF(-rx, mur_haut))
        mur.lineTo(-rx, 0)
        mur.arcTo(QRectF(-rx, -ry, 2 * rx, 2 * ry), 180, 180)
        mur.lineTo(rx, mur_haut)
        mur.closeSubpath()
        remplir(mur, degrade_x(-rx, rx, "#FFFCF2", "#F3EAD6", "#CDBD9C", "#A89878"))

        # Cordes qui ceinturent la yourte
        for k in (4.4, 9.6):
            arc_avant(0, -k, rx, ry, "#A38E6B", 0.55)
            arc_avant(
                0,
                -k + 0.5,
                rx,
                ry,
                QColor(255, 255, 255, 120).name(QColor.NameFormat.HexArgb),
                0.3,
            )

        # Porte en bois peint, au bas du mur (suit la courbure)
        def bas_mur(x):
            return ry * math.sqrt(max(0, 1 - (x / rx) ** 2))

        xd0, xd1 = -9, -1.8
        porte = forme(
            (xd0, -12),
            (xd0, bas_mur(xd0)),
            (xd1, bas_mur(xd1)),
            (xd1, -12),
            ((xd0 + xd1) / 2, -14.2, xd0, -12),
        )
        remplir(porte, degrade(-14, 5, "#D9582F", "#B63E22"))
        painter.save()
        painter.setClipPath(porte, Qt.ClipOperation.IntersectClip)
        trait((xd0 + xd1) / 2, -14, (xd0 + xd1) / 2, 6, "#F2C14E", 0.55)
        for y in (-8.5, -3.5):
            trait(xd0, y, xd1, y + 0.3, "#F2C14E", 0.5)
        painter.restore()
        painter.setPen(QPen(QColor("#F2C14E"), 0.7))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(porte)
        painter.setPen(Qt.PenStyle.NoPen)
        disque((xd0 + xd1) / 2 + 0.9, -5, 0.5, 0.5, "#F2C14E")
        # Seuil
        remplir(
            forme(
                (xd0 - 0.5, bas_mur(xd0) + 0.2),
                (xd1 + 0.5, bas_mur(xd1) + 0.2),
                (xd1 + 0.8, bas_mur(xd1) + 1.5),
                (xd0 - 0.8, bas_mur(xd0) + 1.5),
            ),
            "#8A6A48",
        )

        # Toit conique, plus large que le mur (avant-toit)
        er = 22
        toit = QPainterPath(QPointF(-er, mur_haut))
        toit.quadTo(-13, mur_haut - 3.6, -5.5, mur_haut - 9)
        toit.lineTo(5.5, mur_haut - 9)
        toit.quadTo(13, mur_haut - 3.6, er, mur_haut)
        toit.arcTo(QRectF(-er, mur_haut - 5.4, 2 * er, 10.8), 0, -180)
        toit.closeSubpath()
        remplir(toit, degrade_x(-er, er, "#FFFDF5", "#F1E8D4", "#C9B997", "#9F9070"))

        # Bandeau peint sous l'avant-toit
        arc_avant(0, mur_haut + 0.9, er - 0.5, 5.2, "#D9582F", 1.8)
        arc_avant(0, mur_haut + 2.2, er - 1.2, 5.0, "#2F6FA8", 0.8)

        # Cordes du toit, qui rayonnent depuis le toono
        painter.save()
        painter.setClipPath(toit, Qt.ClipOperation.IntersectClip)
        for deg in range(12, 180, 15):
            a = math.radians(deg)
            trait(
                5.4 * math.cos(a),
                mur_haut - 9 + 1.7 * math.sin(a),
                er * math.cos(a),
                mur_haut + 5.4 * math.sin(a),
                "#A89674",
                0.35,
            )
        painter.restore()
        arc_avant(0, mur_haut - 4, 14, 3.6, "#B7A584", 0.4)

        # Toono : couronne de bois et ciel
        disque(0, mur_haut - 9, 6, 1.9, "#7A4F32")
        disque(0, mur_haut - 9, 4.6, 1.3, "#86B6DA")
        for deg in range(0, 180, 30):
            a = math.radians(deg)
            trait(
                -4.6 * math.cos(a),
                mur_haut - 9 - 1.3 * math.sin(a),
                4.6 * math.cos(a),
                mur_haut - 9 + 1.3 * math.sin(a),
                "#7A4F32",
                0.35,
            )

        # Tuyau de poêle et fumée
        trait(11, mur_haut - 4.2, 11, mur_haut - 12.5, "#3E3A38", 1.2)
        trait(10, mur_haut - 12.6, 12.2, mur_haut - 12.6, "#2A2726", 1.4)
        for i, (dx, dy, r, a) in enumerate(
            (
                (12, -22, 1.6, 150),
                (14.5, -27, 2.3, 120),
                (18.5, -32, 3.1, 90),
                (24, -36, 3.9, 60),
            )
        ):
            disque(dx, mur_haut + dy + 9, r * 1.2, r, QColor(235, 235, 235, a))
        painter.restore()

    painter.save()

    try:

        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        # 1.1 -- Grand ciel bleu, nuages et aigle
        painter.fillRect(
            QRectF(0, 0, 100, 100), degrade(0, 52, "#3F8FD2", "#8EC3E8", "#E2F0F0")
        )
        nuage(8, 15, 1.2)
        nuage(55, 9, 1.0)
        nuage(72, 24, 0.7)
        aigle = (30, 26)
        remplir(
            forme(
                (aigle[0] - 8, aigle[1] + 1),
                (aigle[0] - 4, aigle[1] - 2.4, aigle[0], aigle[1] - 0.3),
                (aigle[0] + 4, aigle[1] - 2.4, aigle[0] + 8, aigle[1] + 1),
                (aigle[0] + 4, aigle[1] - 0.4, aigle[0], aigle[1] + 1.4),
                (aigle[0] - 4, aigle[1] - 0.4, aigle[0] - 8, aigle[1] + 1),
            ),
            "#3B3128",
        )
        for dx in (-6.2, -4.4, 4.4, 6.2):
            trait(
                aigle[0] + dx,
                aigle[1] + 0.2,
                aigle[0] + dx * 1.07,
                aigle[1] + 1.4,
                "#3B3128",
                0.3,
            )

        # 1.2 -- Chaîne lointaine (Altaï) avec neige
        remplir(
            forme(
                (0, 54),
                (0, 46),
                (10, 40),
                (18, 45),
                (30, 34),
                (42, 46),
                (53, 39),
                (64, 47),
                (74, 35),
                (88, 46),
                (100, 38),
                (100, 54),
            ),
            degrade(34, 54, "#8EA6C0", "#BCCBD0"),
        )
        for pts in (
            ((30, 34), (36, 41.5), (32.5, 40), (30.5, 43), (27, 40), (24.5, 41.6)),
            ((74, 35), (80, 42), (76.5, 40.5), (74.5, 43.5), (71, 40.5), (68.5, 42.5)),
            ((10, 40), (14, 43.7), (11, 43), (8, 44.5), (6, 43.4)),
            ((100, 38), (95, 43), (97.5, 43.6), (100, 45)),
        ):
            remplir(forme(pts[0], *pts[1:]), "#F5F8F8")

        # 1.3 -- Collines et steppe : dorée au loin, verte devant
        remplir(
            forme(
                (0, 62),
                (0, 53),
                (20, 49, 40, 54),
                (62, 58, 80, 52),
                (92, 49, 100, 53),
                (100, 62),
            ),
            degrade(49, 62, "#C3BE80", "#A5B56F"),
        )
        remplir(
            forme((0, 100), (0, 58), (24, 53, 46, 60), (70, 64, 100, 57), (100, 100)),
            degrade(55, 100, "#B7BF78", "#94AD58", "#6F9444"),
        )
        remplir(
            forme((60, 70), (82, 66, 100, 66), (100, 76), (72, 76)),
            QColor(215, 200, 120, 100),
        )
        remplir(
            forme((0, 70), (22, 64, 40, 69), (30, 74), (0, 78)),
            QColor(215, 200, 120, 90),
        )

        # Petite yourte lointaine et troupeau de moutons
        yourte(18, 63, 0.3)
        for x, y in (
            (28, 62),
            (31, 63.4),
            (34, 61.8),
            (37, 63),
            (30, 65),
            (35, 65.4),
            (41, 64.2),
        ):
            disque(x, y, 1.15, 0.8, "#F4F0E6")
            disque(x + 0.9, y - 0.2, 0.5, 0.45, "#4A3F36")

        # Piste en terre vers la yourte
        remplir(
            forme(
                (60, 78),
                (65, 78),
                (62, 83, 71, 89),
                (80, 95, 96, 100),
                (50, 100),
                (62, 94, 56, 89),
                (49, 84, 60, 78),
            ),
            degrade(78, 100, "#D9C79A", "#B79F6C"),
        )

        # 1.4 -- Yourte principale
        yourte(70, 76, 1.0)

        # 1.5 -- Chevaux
        cheval(25, 94, 1.3, False, False, "#8B5636", "#6A3F28", "#2E2420")
        cheval(84, 89, 0.85, True, True, "#C8B08A", "#A78F69", "#6E5A44")

        # 1.6 -- Herbes et fleurs sauvages
        for _ in range(85):
            x = hasard.uniform(0, 100)
            y = hasard.uniform(80, 100)
            h = 1.6 + (y - 80) * 0.11
            teinte = hasard.choice(("#5F8A3C", "#7FA64B", "#4E7A33"))
            trait(x, y, x - h * 0.25, y - h, teinte, 0.45)
            trait(x + 0.3, y, x + h * 0.3, y - h * 0.9, teinte, 0.45)
        for x, y, couleur in (
            (6, 97, "#F2D46A"),
            (14, 99, "#FFFFFF"),
            (44, 97, "#E87A8A"),
            (52, 99, "#F2D46A"),
            (60, 96, "#FFFFFF"),
            (92, 97, "#B78AD0"),
            (97, 93, "#F2D46A"),
            (36, 92, "#FFFFFF"),
        ):
            disque(x, y, 0.9, 0.7, couleur)
            disque(x, y, 0.35, 0.3, "#E0A63C")

    finally:
        painter.restore()
