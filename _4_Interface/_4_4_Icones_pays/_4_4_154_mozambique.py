################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.154 – Mozambique                                                         #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math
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


def draw_mozambique_icon(painter: QPainter, centre: QPointF, taille: float):
    """Collines de thé de Gurúè sous le mont Namuli, dans la brume (100 x 100)."""

    hasard = random.Random(4999)  # dessin identique à chaque affichage

    # ------------------------------------------------------------------ outils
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

    def poly(points):
        return forme(points[0], *points[1:])

    def degrade(y1, y2, *stops):
        g = QLinearGradient(0, y1, 0, y2)
        n = len(stops) - 1
        for i, c in enumerate(stops):
            g.setColorAt(i / n, QColor(c))
        return g

    def degrade_x(x1, x2, *stops):
        g = QLinearGradient(x1, 0, x2, 0)
        n = len(stops) - 1
        for i, c in enumerate(stops):
            g.setColorAt(i / n, QColor(c))
        return g

    def remplir(path, couleur):
        brosse = QColor(couleur) if isinstance(couleur, str) else couleur
        painter.setPen(Qt.PenStyle.NoPen)
        painter.fillPath(path, brosse)

    def trait(p1, p2, couleur, epaisseur):
        pen = QPen(QColor(couleur) if isinstance(couleur, str) else couleur, epaisseur)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        painter.drawLine(QPointF(*p1), QPointF(*p2))
        painter.setPen(Qt.PenStyle.NoPen)

    def courbe(depart, controle, arrivee, couleur, epaisseur):
        path = QPainterPath(QPointF(*depart))
        path.quadTo(*controle, *arrivee)
        pen = QPen(QColor(couleur) if isinstance(couleur, str) else couleur, epaisseur)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.strokePath(path, pen)

    def polyligne(points, couleur, epaisseur):
        path = QPainterPath(QPointF(*points[0]))
        for p in points[1:]:
            path.lineTo(*p)
        pen = QPen(QColor(couleur) if isinstance(couleur, str) else couleur, epaisseur)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        painter.strokePath(path, pen)

    def disque(x, y, rx, ry, couleur):
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(couleur if isinstance(couleur, QColor) else QColor(couleur))
        painter.drawEllipse(QPointF(x, y), rx, ry)

    def halo(x, y, rayon, couleur, alpha=200):
        g = QRadialGradient(x, y, rayon)
        c = QColor(couleur)
        c.setAlpha(alpha)
        g.setColorAt(0, c)
        c2 = QColor(couleur)
        c2.setAlpha(0)
        g.setColorAt(1, c2)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(g)
        painter.drawEllipse(QPointF(x, y), rayon, rayon)

    def lagune(x, y, rx, ry, couleur, alpha=170):
        """Nuage ou nappe de brume : halo aplati."""
        painter.save()
        painter.translate(x, y)
        painter.scale(1, ry / rx)
        halo(0, 0, rx, couleur, alpha)
        painter.restore()

    def brume(y1, y2, alpha):
        """Bande de brume matinale, plus dense vers le bas."""
        g = QLinearGradient(0, y1, 0, y2)
        g.setColorAt(0, QColor(255, 244, 232, 0))
        g.setColorAt(1, QColor(255, 244, 232, alpha))
        painter.fillRect(QRectF(0, y1, 100, y2 - y1), g)

    def drapeau(x0, y0, l, h):
        """Drapeau vert, noir et jaune, à triangle rouge, qui flotte (rapport 2:3)."""

        def pt(u, v):
            return (
                x0 + u * l / 24,
                y0 + v * h / 16 + 0.6 * (u / 24) * math.sin(u * 0.5),
            )

        def rect(u0, u1, v0, v1, couleur):
            haut = [pt(u0 + (u1 - u0) * k / 8, v0) for k in range(9)]
            bas = [pt(u1 - (u1 - u0) * k / 8, v1) for k in range(9)]
            remplir(poly(haut + bas), couleur)

        rect(0, 24, 0, 4.9, "#007A3D")
        rect(0, 24, 4.9, 5.9, "#FFFFFF")
        rect(0, 24, 5.9, 10.1, "#111111")
        rect(0, 24, 10.1, 11.1, "#FFFFFF")
        rect(0, 24, 11.1, 16, "#FCE300")
        triangle = [pt(0, 0)] + [pt(10.5 * k / 6, 8 * k / 6) for k in range(1, 6)]
        triangle += [pt(10.5, 8)] + [
            pt(10.5 * (6 - k) / 6, 16 - 8 * (6 - k) / 6) for k in range(1, 6)
        ]
        triangle += [pt(0, 16)]
        remplir(poly(triangle), "#CE1126")
        # Emblème simplifié : étoile, livre, houe et fusil croisés
        points = []
        for k in range(10):
            ang = -math.pi / 2 + k * math.pi / 5
            rayon = 2.0 if k % 2 == 0 else 0.85
            points.append(pt(3.8 + rayon * math.cos(ang), 4.3 + rayon * math.sin(ang)))
        remplir(poly(points), "#FCE300")
        trait(pt(1.6, 12.6), pt(6.2, 7.8), "#111111", 0.35)
        trait(pt(6.2, 12.6), pt(1.6, 7.8), "#FCE300", 0.35)
        remplir(
            poly([pt(2.4, 9.6), pt(5.4, 9.6), pt(5.4, 11.2), pt(2.4, 11.2)]), "#FFFFFF"
        )

    def arbre_ombrage(x, y, h):
        """Arbre d'ombrage des théiers : fût mince, houppier en parasol."""
        courbe(
            (x, y),
            (x + h * 0.06, y - h * 0.5),
            (x, y - h),
            "#5C4533",
            max(0.3, h * 0.035),
        )
        cy = y - h
        for dx, dy, rx, ry, c in (
            (0, 0.04, 0.34, 0.12, "#245A2E"),
            (-0.18, -0.02, 0.22, 0.1, "#2F6E34"),
            (0.18, -0.01, 0.22, 0.1, "#2F6E34"),
            (-0.04, -0.07, 0.26, 0.09, "#3F8A3E"),
            (0.1, -0.1, 0.16, 0.07, "#6FB43E"),
        ):
            disque(x + dx * h, cy + dy * h, rx * h, ry * h, c)

    def maison(x, y, s, mur, toit):
        """Petite maison au toit de tôle."""
        remplir(
            poly(
                [
                    (x - 2.4 * s, y),
                    (x - 2.4 * s, y - 2.2 * s),
                    (x + 2.4 * s, y - 2.2 * s),
                    (x + 2.4 * s, y),
                ]
            ),
            mur,
        )
        remplir(
            poly(
                [
                    (x - 3.0 * s, y - 2.1 * s),
                    (x, y - 4.2 * s),
                    (x + 3.0 * s, y - 2.1 * s),
                ]
            ),
            toit,
        )
        painter.fillRect(
            QRectF(x - 0.5 * s, y - 1.5 * s, 1.0 * s, 1.5 * s), QColor("#5A3A28")
        )

    def cueilleuse(x, y, s, capulana, motif, haut, foulard):
        """Cueilleuse de thé en capulana, panier tressé dans le dos."""
        painter.save()
        painter.translate(x, y)
        painter.scale(s, s)
        peau = "#8A5A3A"
        disque(0, 0.3, 3.4, 0.6, QColor(20, 50, 20, 100))
        trait((-0.8, -4), (-0.9, -0.4), peau, 0.9)
        trait((0.8, -4), (0.9, -0.4), peau, 0.9)
        remplir(poly([(-1.8, -9.2), (1.8, -9.2), (2.6, -3.4), (-2.6, -3.4)]), capulana)
        for k in range(3):
            yy = -4.2 - k * 1.7
            trait((-2.3 + k * 0.2, yy), (2.3 - k * 0.2, yy), motif, 0.35)
        disque(0, -7.6, 0.35, 0.35, motif)
        # Panier dans le dos
        remplir(
            poly([(-3.0, -13.6), (-5.8, -13.0), (-5.4, -8.0), (-2.6, -8.6)]), "#B98A4A"
        )
        for k in range(4):
            trait(
                (-3.0 - k * 0.7, -13.4 + k * 0.1),
                (-2.7 - k * 0.7, -8.4),
                QColor(110, 70, 30, 120),
                0.2,
            )
        remplir(poly([(-1.5, -9.2), (1.5, -9.2), (1.4, -13.2), (-1.4, -13.2)]), haut)
        trait((1.3, -12.6), (3.8, -9.2), peau, 0.8)
        trait((-1.3, -12.6), (-2.4, -9.6), peau, 0.8)
        disque(3.9, -9.0, 0.7, 0.5, "#9AD65A")
        courbe((-1.1, -15.6), (-2.2, -15.2), (-3.0, -13.2), "#6A4A2A", 0.35)
        disque(0, -14.8, 1.25, 1.35, peau)
        remplir(
            forme(
                (-1.35, -14.9),
                (-1.4, -17.0, 0, -17.2),
                (1.4, -17.0, 1.35, -14.9),
                (0, -15.7, -1.35, -14.9),
            ),
            foulard,
        )
        painter.restore()

    # ------------------------------------------------------------ collines
    # (base, a1, w1, p1, a2, w2, p2, profondeur)
    loin = (47, 2.0, 0.07, 0.5, 1.0, 0.19, 1.2, 9)
    col_b = (54, 3.5, 0.06, 2.0, 1.5, 0.15, 0.3, 14)
    col_c = (65, 4.5, 0.05, 4.0, 1.8, 0.13, 2.2, 20)
    col_d = (80, 3.2, 0.045, 1.0, 1.5, 0.11, 0.4, 26)

    def fy(h, x):
        base, a1, w1, p1, a2, w2, p2, _ = h
        return base + a1 * math.sin(x * w1 + p1) + a2 * math.sin(x * w2 + p2)

    def corps_colline(h, haut, bas):
        points = [(x, fy(h, x)) for x in range(-2, 104, 2)]
        remplir(
            poly(points + [(102, 102), (-2, 102)]),
            degrade(h[0] - 5, h[0] + h[7], haut, bas),
        )

    def rangs_de_the(h, n, clair, sombre, ep0, ep1, expo=1.35):
        """Rangées de théiers qui épousent le relief, de plus en plus larges vers l'avant."""
        for i in range(n):
            t = ((i + 1) / (n + 1)) ** expo
            ep = ep0 + (ep1 - ep0) * t
            ligne = [(x, fy(h, x) + t * h[7]) for x in range(-2, 104, 2)]
            polyligne([(x, y + ep * 0.55) for x, y in ligne], sombre, ep * 0.7)
            polyligne(ligne, clair, ep)

    def sillons(h, xs, couleur):
        """Chemins de terre rouge qui coupent les rangées."""
        for x in xs:
            trait(
                (x, fy(h, x) + 0.4),
                (x + hasard.uniform(-3, 3), fy(h, x) + h[7] * 0.85),
                couleur,
                0.4,
            )

    def chemin(points, largeur):
        path = QPainterPath(QPointF(*points[0]))
        for i in range(1, len(points) - 1):
            milieu = (
                (points[i][0] + points[i + 1][0]) / 2,
                (points[i][1] + points[i + 1][1]) / 2,
            )
            path.quadTo(QPointF(*points[i]), QPointF(*milieu))
        path.lineTo(QPointF(*points[-1]))
        for couleur, ep in (("#A85A32", largeur), ("#D48C5A", largeur * 0.5)):
            pen = QPen(QColor(couleur), ep)
            pen.setCapStyle(Qt.PenCapStyle.RoundCap)
            pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
            painter.strokePath(path, pen)

    painter.save()

    try:

        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        # 1.1 -- Ciel du petit matin -------------------------------------------
        painter.fillRect(
            QRectF(0, 0, 100, 100),
            degrade(0, 46, "#5FA8E4", "#A8D4EE", "#F2E6D4", "#FFE8C4"),
        )
        halo(14, 24, 24, "#FFE9B8", 160)
        disque(14, 24, 3.4, 3.4, "#FFF3D6")
        for x, y, w in ((38, 4, 18), (76, 5, 20), (0, 8, 14)):
            for dx, dy, r in (
                (0, 0, 3.4),
                (3.6, -1.4, 4.4),
                (7.8, 0, 3.4),
                (4, 1.2, 4.8),
            ):
                disque(
                    x + dx * w / 14,
                    y + dy,
                    r * w / 14 * 1.2,
                    r * 0.62 * w / 14,
                    QColor(255, 255, 255, 200),
                )

        # 1.2 -- Le mont Namuli : dôme de granite dressé au-dessus de la forêt -
        massif = [
            (0, 41),
            (8, 37),
            (16, 33),
            (24, 29),
            (32, 24),
            (40, 19),
            (46, 16),
            (50, 17),
            (53, 14),
            (58, 10),
            (63, 9),
            (68, 11),
            (72, 16),
            (76, 22),
            (82, 28),
            (90, 32),
            (100, 35),
            (100, 52),
            (0, 52),
        ]
        remplir(
            poly(massif),
            degrade_x(0, 100, "#EBD3BE", "#C9B6B8", "#9A92A6", "#7C7690"),
        )
        painter.save()
        painter.setClipPath(poly(massif), Qt.ClipOperation.IntersectClip)
        # Joints d'exfoliation concentriques
        for r in (8, 14, 20, 26, 32):
            courbe(
                (63 - r * 1.6, 9 + r * 0.95),
                (63, 9 - r * 0.25),
                (63 + r * 1.6, 9 + r * 0.95),
                QColor(70, 60, 80, 50),
                0.35,
            )
        # Coulures sombres sur la roche nue
        for _ in range(46):
            x = hasard.uniform(38, 90)
            y0 = hasard.uniform(12, 30)
            trait(
                (x, y0),
                (x + hasard.uniform(-0.6, 0.6), y0 + hasard.uniform(4, 13)),
                QColor(60, 54, 70, 85),
                hasard.uniform(0.3, 0.9),
            )
        for _ in range(16):
            x = hasard.uniform(36, 80)
            y0 = hasard.uniform(12, 26)
            trait(
                (x, y0),
                (x + hasard.uniform(-0.5, 0.5), y0 + hasard.uniform(3, 8)),
                QColor(255, 240, 220, 80),
                0.4,
            )
        # Forêt de pied : arbres serrés, lisière irrégulière
        lisiere = [(x, 34.6 + 3.2 * math.sin(x * 0.31)) for x in range(-2, 104, 2)]
        remplir(
            poly(lisiere + [(102, 52), (-2, 52)]),
            degrade(32, 52, "#3F6E52", "#2E5A42"),
        )
        for x in range(-2, 104, 2):
            y = 33.5 + 3.2 * math.sin(x * 0.31) + hasard.uniform(-1.2, 1.2)
            disque(
                x,
                y + 1.5,
                hasard.uniform(1.6, 2.6),
                hasard.uniform(1.4, 2.2),
                hasard.choice(("#3F6E52", "#4C7E5A", "#34614A")),
            )
        painter.restore()
        # Nuages accrochés aux flancs du Namuli
        lagune(52, 21, 12, 2.0, "#FFFFFF", 210)
        lagune(74, 23, 12, 1.8, "#FFFFFF", 200)
        lagune(60, 15, 8, 1.3, "#FFFFFF", 170)
        lagune(30, 30, 10, 1.6, "#FFFFFF", 190)
        brume(30, 46, 190)

        # 1.3 -- Collines lointaines, noyées de brume --------------------------
        corps_colline(loin, "#8DB48C", "#6C9A74")
        rangs_de_the(
            loin, 4, QColor(150, 196, 130, 200), QColor(70, 120, 84, 140), 0.25, 0.6
        )
        for x, y, h in ((16, 47, 4.4), (46, 47.8, 4), (72, 46.6, 4.6), (92, 47.4, 4)):
            arbre_ombrage(x, y + 0.6, h)
        brume(42, 56, 150)

        # 1.4 -- Deuxième colline : village, poste de thé et drapeau -----------
        corps_colline(col_b, "#86BE5C", "#5C9C46")
        rangs_de_the(col_b, 8, "#9CD064", "#3E8A34", 0.5, 1.4)
        sillons(col_b, (30, 58, 77), QColor(196, 120, 74, 110))
        for x, dy, s in ((17, 0.6, 0.8), (22, 0.9, 0.9), (27, 0.5, 0.7)):
            maison(x, fy(col_b, x) + dy + 1.2, s, "#F0E6D0", "#B2543A")
        for x, t, h in ((6, 0.3, 7), (40, 0.2, 8), (62, 0.28, 7.5), (95, 0.3, 7)):
            arbre_ombrage(x, fy(col_b, x) + t * col_b[7], h)
        maison(76, fy(col_b, 76) + 1.4, 1.1, "#F4EEDC", "#8C8C94")
        base_mat = fy(col_b, 84) + 0.6
        trait((84, base_mat), (84, 38.5), "#6A5A4A", 0.5)
        disque(84, 38.3, 0.6, 0.6, "#D9B25A")
        drapeau(84.6, 39.2, 14, 9.3)
        brume(50, 62, 130)

        # 1.5 -- 3e colline : rangs de thé et route de terre rouge -------------
        corps_colline(col_c, "#8ECB54", "#62A63E")
        rangs_de_the(col_c, 10, "#A2D866", "#3F8F34", 0.7, 2.0)
        sillons(col_c, (14, 44, 70, 90), QColor(196, 120, 74, 110))
        chemin(
            [(-2, 71), (18, 69), (34, 74), (52, 70), (68, 74), (84, 70), (102, 72)], 1.5
        )
        for x, t, h in (
            (8, 0.45, 12),
            (30, 0.4, 13),
            (58, 0.35, 12),
            (80, 0.45, 13),
            (97, 0.4, 12),
        ):
            arbre_ombrage(x, fy(col_c, x) + t * col_c[7], h)
        cueilleuse(47, 77.4, 0.55, "#D4442E", "#FFD84A", "#F4F0E0", "#2E6FD0")
        cueilleuse(84, 79.4, 0.5, "#2E6FD0", "#FFFFFF", "#E8A33A", "#D4442E")
        brume(60, 74, 90)

        # 1.6 -- Premier plan : buissons de thé en quinconce, cueilleuses ------
        corps_colline(col_d, "#6FB63E", "#4A9632")
        personnes = [
            (24, 92, 1.1, ("#E8503A", "#FFD84A", "#F4F0E0", "#2E6FD0")),
            (72, 88, 0.95, ("#2E8FD0", "#FFFFFF", "#E8A33A", "#E8503A")),
        ]
        en_attente = list(personnes)
        n = 8
        for i in range(n):
            t = ((i + 1) / (n + 1)) ** 1.3
            for p in list(en_attente):
                if fy(col_d, p[0]) + t * col_d[7] >= p[1] - 0.8:
                    cueilleuse(p[0], p[1], p[2], *p[3])
                    en_attente.remove(p)
            s = 2.4 + t * 5.5
            x = -2 + (i % 2) * s * 0.5
            while x < 104:
                y = fy(col_d, x) + t * col_d[7]
                disque(x, y + s * 0.15, s * 0.62, s * 0.4, "#2F7A2C")
                disque(x - s * 0.1, y - s * 0.1, s * 0.58, s * 0.34, "#5FAA38")
                disque(x - s * 0.22, y - s * 0.22, s * 0.34, s * 0.18, "#A4DA62")
                x += s * 0.95
        for p in en_attente:
            cueilleuse(p[0], p[1], p[2], *p[3])

        # 1.7 -- Arbres d'ombrage en bordure et oiseaux ------------------------
        arbre_ombrage(5, 99, 34)
        arbre_ombrage(97, 92, 26)
        for x, y, e in ((28, 12, 1.0), (35, 9, 0.75), (22, 8, 0.7)):
            courbe((x - 2 * e, y), (x - e, y - 1.3 * e), (x, y), "#6A8AA8", 0.5)
            courbe((x, y), (x + e, y - 1.3 * e), (x + 2 * e, y), "#6A8AA8", 0.5)

    finally:
        painter.restore()
