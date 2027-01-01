################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.173 – Oman                                                               #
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


def draw_oman_icon(painter: QPainter, centre: QPointF, taille: float):
    """Port de Mutrah (Mascate), son fort et un boutre, sous les Hajar (100 x 100)."""

    hasard = random.Random(4173)  # dessin identique à chaque affichage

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

    def rogner(path):
        """Découpe à l'intérieur de la découpe en cours (utile pour le reflet)."""
        painter.setClipPath(path, Qt.ClipOperation.IntersectClip)

    def merlons(x0, x1, y, h, pas, couleur):
        """Merlons arrondis, typiques des forts omanais."""
        n = max(2, round((x1 - x0) / pas))
        largeur = (x1 - x0) / (n * 1.45 - 0.45)
        for k in range(n):
            x = x0 + k * largeur * 1.45
            remplir(
                forme(
                    (x, y + 0.3),
                    (x, y - h * 0.6),
                    (x + largeur / 2, y - h * 1.4, x + largeur, y - h * 0.6),
                    (x + largeur, y + 0.3),
                ),
                couleur,
            )

    def arche(x, y, largeur, h, couleur):
        """Baie en arc brisé, posée sur la ligne y."""
        remplir(
            forme(
                (x, y),
                (x, y - h * 0.65),
                (x + largeur * 0.08, y - h * 0.9, x + largeur / 2, y - h),
                (x + largeur * 0.92, y - h * 0.9, x + largeur, y - h * 0.65),
                (x + largeur, y),
            ),
            couleur,
        )

    def drapeau(x0, y0, l, h):
        """Drapeau d'Oman : blanc, rouge, vert, bande à la hampe et emblème."""

        def pt(u, v):
            return (
                x0 + u * l / 28,
                y0 + v * h / 16 + 0.5 * (u / 28) * math.sin(u * 0.45),
            )

        def rect(u0, u1, v0, v1, couleur):
            haut = [pt(u0 + (u1 - u0) * k / 8, v0) for k in range(9)]
            bas = [pt(u1 - (u1 - u0) * k / 8, v1) for k in range(9)]
            remplir(poly(haut + bas), couleur)

        rect(0, 28, 0, 16, "#DB161B")
        rect(7.6, 28, 0, 5.4, "#FFFFFF")
        rect(7.6, 28, 10.6, 16, "#008000")
        # Emblème : deux sabres croisés et un khanjar
        trait(pt(1.4, 1.2), pt(6.2, 5.8), "#FFFFFF", 0.28)
        trait(pt(6.2, 1.2), pt(1.4, 5.8), "#FFFFFF", 0.28)
        trait(pt(3.8, 0.9), pt(3.8, 3.4), "#FFFFFF", 0.55)
        courbe(pt(3.8, 3.4), pt(4.0, 7.0), pt(1.8, 5.0), "#FFFFFF", 0.55)

    def tour(cx, r, haut, bas):
        """Tour ronde en pierre claire, avec assises, corniche et merlons."""
        remplir(
            forme((cx - r, bas), (cx - r, haut), (cx + r, haut), (cx + r, bas)),
            degrade_x(cx - r, cx + r, "#FBEBC6", "#EBCF9C", "#C49C68", "#97724A"),
        )
        y = haut + 4.2
        while y < bas:
            courbe(
                (cx - r, y), (cx, y + 1.2), (cx + r, y), QColor(130, 95, 55, 75), 0.22
            )
            y += 3.0
        painter.fillRect(
            QRectF(cx - r - 0.6, haut, 2 * r + 1.2, 1.4), QColor("#C9A572")
        )
        x = cx - r
        while x < cx + r - 0.5:
            remplir(
                poly([(x, haut + 1.4), (x + 0.9, haut + 1.4), (x + 0.45, haut + 2.8)]),
                "#8E6D44",
            )
            x += 1.55
        merlons(cx - r - 0.6, cx + r + 0.6, haut, 2.3, 2.7, "#F0D7A4")
        for dx in (-r * 0.45, r * 0.3):
            arche(cx + dx, haut + 9.6, 1.5, 3.4, "#3A2E30")

    def tour_de_guet(x, y, s, couleur, ombre):
        """Petite tour de guet perchée sur une crête."""
        remplir(
            poly([(x - 1.5 * s, y), (x - 1.1 * s, y - 5 * s), (x, y - 5 * s), (x, y)]),
            couleur,
        )
        remplir(
            poly([(x, y), (x, y - 5 * s), (x + 1.1 * s, y - 5 * s), (x + 1.5 * s, y)]),
            ombre,
        )
        merlons(x - 1.5 * s, x + 1.5 * s, y - 5 * s, 0.9 * s, 1.1 * s, couleur)
        painter.fillRect(
            QRectF(x - 0.5 * s, y - 3.6 * s, 0.6 * s, 1.2 * s), QColor("#4A3430")
        )

    def personne(x, y, coiffe):
        """Passant en dishdasha blanche."""
        disque(x + 0.3, y + 0.1, 1.2, 0.3, QColor(90, 60, 40, 90))
        remplir(
            poly([(x - 0.9, y), (x - 0.5, y - 3), (x + 0.5, y - 3), (x + 0.9, y)]),
            degrade_x(x - 0.9, x + 0.9, "#FFFFFF", "#D9D6D0"),
        )
        disque(x, y - 3.5, 0.55, 0.6, "#B98260")
        disque(x, y - 4.0, 0.65, 0.4, coiffe)

    def lampadaire(x, y):
        """Lampadaire ouvragé de la corniche."""
        trait((x, y), (x, y - 6.6), "#3E4A52", 0.35)
        courbe((x, y - 5.6), (x + 1.6, y - 7.6), (x + 1.8, y - 5.6), "#3E4A52", 0.25)
        disque(x, y - 7.2, 0.65, 0.75, "#F7D57A")
        disque(x + 1.8, y - 5.3, 0.4, 0.45, "#F7D57A")
        trait((x - 0.7, y), (x + 0.7, y), "#3E4A52", 0.6)

    def palmier(x0, y0, x1, y1, s):
        """Palmier dattier : stipe écaillé, palmes découpées et régimes de dattes."""
        cx_, cy_ = x0 + (x1 - x0) * 0.2, (y0 + y1) / 2

        remplir(
            forme(
                (x0 - 1.6 * s, y0),
                (cx_ - 1.0 * s, cy_, x1 - 0.9 * s, y1),
                (x1 + 0.9 * s, y1),
                (cx_ + 1.3 * s, cy_, x0 + 1.6 * s, y0),
            ),
            degrade_x(min(x0, x1) - 2, max(x0, x1) + 2, "#A9825A", "#5C4330"),
        )
        for k in range(1, 15):
            t = k / 15
            xt = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * cx_ + t * t * x1
            yt = y0 + (y1 - y0) * t
            trait((xt - 1.2 * s, yt - 0.3), (xt, yt + 0.5), "#4A3526", 0.35)
            trait((xt, yt + 0.5), (xt + 1.2 * s, yt - 0.3), "#4A3526", 0.35)

        for dx, dy, ex, ey, couleur in (
            (-6, -9, -11, -5, "#2C6B33"),
            (6, -10, 11, -6, "#2C6B33"),
            (-9, -4, -13, 4, "#37803A"),
            (9, -5, 13, 3, "#37803A"),
            (-5, -2, -8, 8, "#2C6B33"),
            (6, -1, 8, 8, "#2C6B33"),
            (-2, -11, -5, -11, "#4C9A43"),
            (3, -12, 5, -10, "#4C9A43"),
            (-8, -8, -13, -1, "#56A548"),
            (8, -8, 13, -2, "#56A548"),
        ):
            mx, my = x1 + dx * s, y1 + dy * s
            fx, fy = x1 + ex * s, y1 + ey * s
            courbe((x1, y1), (mx, my), (fx, fy), couleur, 0.45 * s)
            for k in range(2, 15):
                t = k / 15
                px = (1 - t) ** 2 * x1 + 2 * (1 - t) * t * mx + t * t * fx
                py = (1 - t) ** 2 * y1 + 2 * (1 - t) * t * my + t * t * fy
                tx = (1 - t) * (mx - x1) + t * (fx - mx)
                ty = (1 - t) * (my - y1) + t * (fy - my)
                norme = math.hypot(tx, ty) or 1
                tx, ty = tx / norme, ty / norme
                long = 3.4 * s * (1 - 0.55 * t)
                for cote in (-1, 1):
                    trait(
                        (px, py),
                        (
                            px + (tx * 0.6 - ty * cote * 0.7) * long,
                            py + (ty * 0.6 + tx * cote * 0.7) * long + 0.6 * s,
                        ),
                        couleur,
                        0.5 * s,
                    )

        for dx, dy in ((-2.0, 2.0), (1.8, 2.3)):
            trait((x1, y1), (x1 + dx * s, y1 + dy * s), "#C9902E", 0.35 * s)
            for _ in range(11):
                disque(
                    x1 + (dx + hasard.uniform(-0.8, 0.8)) * s,
                    y1 + (dy + hasard.uniform(-0.6, 1.8)) * s,
                    0.55 * s,
                    0.7 * s,
                    hasard.choice(("#E0962A", "#C8701F", "#F0B23C")),
                )
        disque(x1, y1, 1.3 * s, 1.1 * s, "#6E5030")

    def boutre(x, y, s):
        """Boutre omanais à voile latine, proue à gauche et haute poupe sculptée."""
        painter.save()
        painter.translate(x, y)
        painter.scale(s, s)
        disque(-1, 3.2, 23, 1.4, QColor(8, 55, 85, 125))

        # Mât, antenne et voile latine gonflée par la brise
        trait((1.2, -3), (-1.2, -28), "#5A3A22", 1.0)
        voile = forme(
            (-18, -11),
            (10, -33),
            (15.5, -21, 12.5, -8),
            (-3, -5.6, -18, -11),
        )
        remplir(voile, degrade_x(-18, 15, "#E4CFA2", "#FFF6DF", "#F3E2B8", "#D5B986"))
        painter.save()
        rogner(voile)
        for k in range(1, 8):
            u = k / 8
            courbe(
                (-18 + 28 * u, -11 - 22 * u),
                (-10 + 23 * u, -13 - 9 * u),
                (-18 + 30.5 * u, -9),
                QColor(150, 115, 70, 80),
                0.22,
            )
        painter.restore()
        trait((-19.5, -9.8), (11.2, -34), "#6B4428", 0.8)
        trait((-1.2, -28), (17.5, -10), QColor(80, 55, 35, 170), 0.22)
        trait((-1.2, -28), (-22, -8), QColor(80, 55, 35, 170), 0.22)
        remplir(
            forme((11.2, -34), (14, -35.4, 17.8, -33.8), (14.4, -33.4, 11.6, -32.6)),
            "#DB161B",
        )

        # Coque en bois
        coque = forme(
            (-23, -8.4),
            (-8, -1.8, 8, -4),
            (9.6, -8.6),
            (19, -10.6),
            (17.4, -2.6),
            (16, 1.4, 12, 2.6),
            (0, 4, -11, 2.6),
            (-16, -1, -23, -8.4),
        )
        remplir(coque, degrade(-10, 4, "#B57B45", "#83502E", "#3C2214"))
        painter.save()
        rogner(coque)
        for dy in (-1.8, 0.0, 1.8):
            courbe(
                (-22, -6 + dy),
                (-7, 0.6 + dy),
                (19, -2.6 + dy),
                QColor(45, 22, 10, 140),
                0.25,
            )
        courbe((-19, -2), (-5, 4.6), (19, 0.6), "#F6F0E2", 0.7)
        painter.restore()
        courbe((-23, -8.4), (-8, -1.8), (8, -4), "#E8B957", 0.8)
        trait((8, -4), (9.6, -8.6), "#E8B957", 0.6)
        trait((9.6, -8.6), (19, -10.6), "#E8B957", 0.8)
        for k in range(3):
            xf, yf = 10.6 + k * 2.4, -5.8 - k * 0.5
            painter.fillRect(QRectF(xf - 0.25, yf - 0.25, 1.7, 2.3), QColor("#E8B957"))
            painter.fillRect(QRectF(xf, yf, 1.2, 1.8), QColor("#2E1C14"))
        for k in range(8):
            disque(-15 + k * 2.9, -2.9 + math.sin(k * 0.42), 0.35, 0.35, "#F1CF7A")
        trait((-23, -8.4), (-24.4, -10.6), "#5A3A22", 1.0)
        disque(-24.5, -10.9, 0.75, 0.75, "#E8B957")
        painter.restore()

    def barque(x, y, s, coque, bande):
        """Barque de pêche effilée, vue de profil."""
        painter.save()
        painter.translate(x, y)
        painter.scale(s, s)
        disque(0, 2.4, 14, 1.0, QColor(8, 55, 85, 120))
        remplir(
            forme((-15, -4.4), (-2, -1.4, 12, -3), (10, 2), (-9, 2), (-13, 0)),
            "#F8F3E6",
        )
        remplir(forme((-12.4, 0), (11, -0.4), (10, 2), (-9, 2)), coque)
        courbe((-14.6, -4.0), (-2, -1.0), (11.8, -2.7), bande, 0.9)
        trait((3, -2.4), (3, -7.6), "#6B4E36", 0.4)
        trait((8, -2.6), (8, -7.6), "#6B4E36", 0.4)
        remplir(poly([(1.6, -7.4), (9.4, -7.4), (8.4, -9), (2.6, -9)]), bande)
        remplir(poly([(10.4, -3), (12.6, -3), (13, 0.6), (11, 0.6)]), "#3A3C44")
        disque(11.4, -3.6, 1.1, 0.9, "#55585F")
        painter.restore()

    # --------------------------------------------- décor réfléchi dans le port
    def decor():
        """Mosquée, maisons, fort et brûle-encens : dessinés deux fois (reflet)."""
        rr = random.Random(1737)

        # Minaret à faïences bleues
        remplir(
            poly([(20.2, 62), (20.5, 27), (23.9, 27), (24.2, 62)]),
            degrade_x(20.2, 24.2, "#FFFFFF", "#F4EEE2", "#C9C2B8"),
        )
        for y in (33, 38, 43):
            painter.fillRect(QRectF(20.4, y, 3.6, 1.2), QColor("#2C78B4"))
        painter.fillRect(QRectF(19.2, 26.2, 6, 1.5), QColor("#D9CDB4"))
        for k in range(6):
            trait((19.6 + k, 24.8), (19.6 + k, 26.2), "#8A7A60", 0.25)
        trait((19.3, 24.8), (25.1, 24.8), "#8A7A60", 0.35)
        painter.fillRect(QRectF(20.8, 20.4, 2.8, 5.8), QColor("#F4EEE2"))
        arche(21.6, 25, 1.2, 3.2, "#35566E")
        remplir(
            forme(
                (20.3, 20.6),
                (19.8, 17.4, 22.2, 14.6),
                (24.6, 17.4, 24.1, 20.6),
            ),
            degrade_x(20, 24.4, "#6FC3DA", "#2C78B4", "#1D4F86"),
        )
        trait((22.2, 14.8), (22.2, 12), "#D9A93C", 0.4)
        disque(22.2, 12.6, 0.55, 0.55, "#E8B957")

        # Grand dôme à mosaïque bleue
        painter.fillRect(QRectF(27.4, 40, 13.6, 5), QColor("#F1EADC"))
        for k in range(5):
            arche(28.2 + k * 2.6, 43.8, 1.4, 2.8, "#35566E")
        dome = forme(
            (27, 40.4),
            (24.6, 35, 28.6, 31.4),
            (32.6, 29, 34.2, 25.6),
            (35.8, 29, 39.8, 31.4),
            (43.8, 35, 41.4, 40.4),
        )
        remplir(
            dome,
            degrade_x(26, 42.4, "#7FD0DE", "#3A9CC9", "#2470AE", "#174A80"),
        )
        painter.save()
        rogner(dome)
        for k in range(-8, 9):
            xm = 34.2 + k * 2.4
            trait((xm - 8, 24), (xm + 8, 42), QColor(255, 255, 255, 105), 0.25)
            trait((xm + 8, 24), (xm - 8, 42), QColor(255, 255, 255, 105), 0.25)
        for k in range(8):
            disque(27.4 + k * 1.95, 37.2, 0.55, 0.75, "#F6E3A0")
        painter.fillRect(QRectF(25, 38.6, 19, 1.1), QColor("#F4EEE2"))
        painter.restore()
        painter.fillRect(QRectF(26.6, 39.9, 15.2, 1.1), QColor("#D9B25A"))
        trait((34.2, 26), (34.2, 21.6), "#D9A93C", 0.45)
        disque(34.2, 23.8, 0.65, 0.65, "#E8B957")
        courbe((33.3, 21), (34.2, 22.6), (35.1, 21), "#E8B957", 0.35)

        # Maisons blanches du front de mer, à moucharabiehs
        for x0, x1, haut, couleur in (
            (-1, 13, 47, "#FBF6EA"),
            (13, 26, 50.5, "#F1E2C4"),
            (26, 42, 44.5, "#FFFDF6"),
            (42, 49, 52, "#F4E9D4"),
        ):
            base = 62.4
            remplir(
                poly([(x0, base), (x0, haut), (x1, haut), (x1, base)]),
                degrade_x(x0, x1, couleur, QColor(couleur).darker(110).name()),
            )
            merlons(x0, x1, haut, 1.6, 2.2, couleur)
            trait((x0, haut + 1.2), (x1, haut + 1.2), QColor(150, 120, 80, 130), 0.3)
            n = max(2, int((x1 - x0) / 3.8))
            pas = (x1 - x0 - 1.2) / n
            for k in range(n):
                ax = x0 + 0.6 + k * pas + 0.5
                arche(ax - 0.25, base, pas - 0.5, 6.0, "#B99E74")
                arche(
                    ax,
                    base,
                    pas - 1.0,
                    5.4,
                    degrade(base - 6, base, "#3A2A26", "#7A5236"),
                )
                if base - haut > 13:
                    arche(ax + 0.3, haut + 5.8, pas - 1.6, 3.4, "#35566E")

        # Moucharabiehs en bois ouvragé
        for x, y in ((3.2, 53), (15.4, 54), (43.4, 55)):
            painter.fillRect(QRectF(x, y - 2.6, 4.2, 3.4), QColor("#8A5A36"))
            remplir(
                poly(
                    [
                        (x - 0.5, y - 2.6),
                        (x + 0.3, y - 3.8),
                        (x + 3.9, y - 3.8),
                        (x + 4.7, y - 2.6),
                    ]
                ),
                "#6A4028",
            )
            for k in range(1, 6):
                trait((x + k * 0.7, y - 2.2), (x + k * 0.7, y + 0.5), "#D9A86A", 0.18)
            trait((x, y - 0.8), (x + 4.2, y - 0.8), "#4A2C1C", 0.3)
            for dx in (0.6, 3.6):
                trait((x + dx, y + 0.8), (x + dx - 0.2, y + 1.9), "#4A2C1C", 0.4)

        # Portail de la mosquée et frise de faïence
        painter.fillRect(QRectF(26, 46.4, 16, 1.4), QColor("#2C78B4"))
        for k in range(11):
            disque(26.8 + k * 1.45, 47.1, 0.35, 0.35, "#F6E3A0")
        arche(30.4, 62.4, 7.2, 13, "#2C78B4")
        arche(31.3, 62.4, 5.4, 11, "#F1EADC")
        arche(32.2, 62.4, 3.6, 9, degrade(53, 62, "#3A2A26", "#8A5A36"))
        trait((34, 55), (34, 62.4), "#4A2C1C", 0.25)

        # Fort de Mutrah : courtine, donjon et tours
        remplir(
            poly([(65, 56), (65, 38), (91, 38), (91, 56)]),
            degrade_x(65, 91, "#EFD6A4", "#D9B47E", "#B8925E"),
        )
        merlons(65, 91, 38, 2.2, 3.0, "#EBD09C")
        for x in (73.0, 84.8, 87.6):
            arche(x, 46, 1.3, 3.4, "#3A2E30")
        remplir(
            poly([(73.6, 50), (74.2, 30.5), (83.4, 30.5), (84, 50)]),
            degrade_x(73.6, 84, "#FAE6BC", "#E4C390", "#AD8759"),
        )
        for y in (34.5, 37.5, 40.5, 43.5):
            trait((74.1, y), (83.5, y), QColor(130, 95, 55, 75), 0.22)
        painter.fillRect(QRectF(73.6, 30.5, 10.4, 1.3), QColor("#C9A572"))
        merlons(73.6, 84, 30.5, 2.2, 2.7, "#F0D7A4")
        for x in (75.6, 78.1, 80.6):
            arche(x, 37, 1.4, 3.6, "#3A2E30")
        arche(76.8, 48, 4, 7, "#8E6D44")
        arche(77.4, 48, 2.8, 6, "#33261F")
        tour(66, 5.6, 33, 57)
        tour(92.2, 5.8, 27, 54)

        # Éperon rocheux qui porte le fort
        roc = poly(
            [
                (54.5, 63.2),
                (57, 57.5),
                (59.5, 55.5),
                (61, 51),
                (65, 52),
                (69, 48),
                (73, 49.5),
                (76.5, 46.8),
                (81, 47.2),
                (85, 50),
                (88, 45.5),
                (93, 47),
                (97, 43.5),
                (101, 45),
                (101, 63.2),
            ]
        )
        remplir(roc, degrade(44, 63, "#B7825A", "#956245", "#684436"))
        painter.save()
        rogner(roc)
        # Pans éclairés à gauche des arêtes, pans à l'ombre à droite
        for x, y in ((61, 51), (69, 48), (76.5, 46.8), (88, 45.5), (97, 43.5)):
            remplir(
                forme(
                    (x, y),
                    (x + 2.5, y + 3, x + 6, y + 7),
                    (x + 4.5, y + 11),
                    (x + 6, 63),
                    (x + 1, 63),
                    (x + 2, y + 9),
                ),
                QColor(70, 36, 44, 85),
            )
            remplir(
                forme(
                    (x, y),
                    (x - 1.5, y + 4, x - 4.5, y + 6.5),
                    (x - 2.5, y + 8),
                    (x - 3.5, y + 13),
                    (x, y + 7),
                ),
                QColor(244, 194, 140, 80),
            )
        for _ in range(75):
            x, y = rr.uniform(54, 101), rr.uniform(46, 62)
            trait(
                (x, y),
                (x + rr.uniform(0.8, 3), y + rr.uniform(-0.6, 0.9)),
                rr.choice((QColor(62, 34, 34, 100), QColor(240, 190, 135, 90))),
                rr.uniform(0.25, 0.55),
            )
        for _ in range(9):
            x, y = rr.uniform(56, 98), rr.uniform(55, 60)
            disque(x, y, rr.uniform(0.6, 1.3), rr.uniform(0.4, 0.8), "#6E7A46")
        painter.restore()

        # Éperon et brûle-encens géant (mabkhara) de la corniche
        socle = poly(
            [
                (44.5, 63),
                (46, 56),
                (48, 52.5),
                (48.6, 48.6),
                (54.2, 48.2),
                (55.4, 53),
                (58.6, 57),
                (60.5, 63),
            ]
        )
        remplir(socle, degrade_x(44, 61, "#C8936A", "#9A6749", "#6C473A"))
        for p1, p2 in (
            ((49, 50), (47.5, 58)),
            ((53, 50), (55, 61)),
            ((51, 54), (50, 62)),
        ):
            trait(p1, p2, QColor(70, 40, 40, 130), 0.3)
        blanc = degrade_x(46, 56.5, "#FFFFFF", "#F1EDE4", "#B9B2AC")
        remplir(
            forme(
                (48.6, 48.8),
                (50.8, 46.4, 50.2, 43.6),
                (52.4, 43.6),
                (51.8, 46.4, 54, 48.8),
            ),
            blanc,
        )
        remplir(
            forme(
                (45.8, 39), (56.8, 39), (56, 43.8, 51.3, 44.4), (46.6, 43.8, 45.8, 39)
            ),
            blanc,
        )
        remplir(
            forme(
                (46.8, 38.4),
                (47.2, 34.6, 50.2, 33),
                (51.3, 30, 52.4, 33),
                (55.4, 34.6, 55.8, 38.4),
            ),
            blanc,
        )
        painter.fillRect(QRectF(45.4, 38.2, 11.8, 1.3), QColor("#D9B25A"))
        trait((47.4, 41.8), (55.2, 41.8), "#D9B25A", 0.35)
        for k in range(5):
            arche(47.9 + k * 1.45, 37.6, 0.8, 1.9 if k in (0, 4) else 2.6, "#7A6660")
        disque(51.3, 30.6, 0.6, 0.6, "#D9A93C")

        # Écume au pied des rochers
        for x in (45, 49.5, 55, 61, 68, 75, 83, 90, 96):
            trait(
                (x, 63.2),
                (x + rr.uniform(2, 4.5), 63.3),
                QColor(255, 255, 255, 190),
                0.45,
            )

    painter.save()

    try:

        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        # 1.1 -- Ciel chaud du golfe d'Oman ------------------------------------
        painter.fillRect(
            QRectF(0, 0, 100, 100),
            degrade(0, 50, "#2F86D2", "#80C0EA", "#E4EEE8", "#FFE6B8"),
        )
        halo(62, 9, 22, "#FFF2C4", 180)
        disque(62, 9, 3.8, 3.8, "#FFFBE8")
        for x, y, long in ((4, 8, 20), (10, 10.4, 16), (68, 5, 18), (38, 17, 13)):
            courbe(
                (x, y),
                (x + long / 2, y - 2),
                (x + long, y - 0.6),
                QColor(255, 255, 255, 150),
                0.8,
            )
        for x, y, e in ((40, 9, 1.0), (47, 6, 0.75), (34, 6.4, 0.65)):
            courbe((x - 2 * e, y), (x - 1 * e, y - 1.3 * e), (x, y), "#4C5662", 0.4)
            courbe((x, y), (x + 1 * e, y - 1.3 * e), (x + 2 * e, y), "#4C5662", 0.4)

        # 1.2 -- Monts Hajar : crêtes, roche ocre et tours de guet -------------
        lointain = [
            (0, 34),
            (7, 26),
            (12, 29),
            (16, 22),
            (22, 30),
            (30, 26),
            (38, 32),
            (47, 23),
            (53, 27),
            (60, 18),
            (66, 24),
            (73, 17),
            (80, 25),
            (86, 20),
            (93, 29),
            (100, 22),
            (100, 52),
            (0, 52),
        ]
        remplir(poly(lointain), degrade(18, 50, "#8E86A6", "#B59CA2", "#DDBBA0"))
        proche = [
            (0, 41),
            (5, 36),
            (9, 39),
            (15, 33),
            (20, 40),
            (27, 43),
            (34, 39),
            (40, 41),
            (45, 34),
            (50, 39),
            (57, 37),
            (63, 29),
            (68, 34),
            (75, 27),
            (81, 36),
            (87, 31),
            (93, 37),
            (100, 32),
            (100, 63),
            (0, 63),
        ]
        remplir(poly(proche), degrade(28, 60, "#B27A5C", "#C08C62", "#8E664E"))
        painter.save()
        rogner(poly(proche))
        for x, y in proche[:-2]:
            remplir(
                poly([(x, y), (x + 9, y + 15), (x + 3.5, y + 26), (x + 1.5, y + 11)]),
                QColor(86, 48, 62, 85),
            )
            trait((x, y), (x - 6, y + 9), QColor(255, 222, 176, 120), 0.45)
        for _ in range(90):
            x, y = hasard.uniform(0, 100), hasard.uniform(34, 58)
            trait(
                (x, y),
                (x + hasard.uniform(1, 4), y + hasard.uniform(-0.8, 0.8)),
                QColor(80, 44, 40, 65),
                hasard.uniform(0.2, 0.5),
            )
        painter.restore()
        tour_de_guet(16, 23, 0.8, "#D9C0A8", "#A68C88")
        tour_de_guet(73, 18, 0.7, "#D9C0A8", "#A68C88")
        tour_de_guet(45, 35, 1.0, "#F0D6A8", "#B8916A")

        # 1.3 -- Le port de Mutrah : eau turquoise et reflets ------------------
        eau = poly([(0, 67), (46, 64), (48, 60), (100, 60), (100, 100), (0, 100)])
        remplir(eau, degrade(60, 100, "#86D8D6", "#2FAABF", "#177CA6", "#0F5A86"))
        painter.save()
        rogner(eau)
        painter.translate(0, 62.6)
        painter.scale(1, -0.6)
        painter.translate(0, -62.6)
        painter.setOpacity(0.45)
        decor()
        painter.restore()
        painter.save()
        rogner(eau)
        lueur = QLinearGradient(0, 60, 0, 90)
        lueur.setColorAt(0, QColor(120, 210, 220, 30))
        lueur.setColorAt(1, QColor(16, 100, 150, 150))
        painter.fillRect(QRectF(0, 60, 100, 40), lueur)
        y, pas = 63.2, 0.9
        while y < 100:
            for _ in range(6):
                x = hasard.uniform(-8, 100)
                trait(
                    (x, y),
                    (x + hasard.uniform(4, 14), y),
                    QColor(14, 88, 134, 100),
                    0.25 + (y - 60) * 0.008,
                )
            for _ in range(3):
                x = hasard.uniform(0, 100)
                trait(
                    (x, y + 0.3),
                    (x + hasard.uniform(1.5, 5), y + 0.3),
                    QColor(255, 255, 255, 140),
                    0.22,
                )
            y += pas
            pas *= 1.06
        painter.restore()

        # 1.4 -- La mosquée, les maisons, le brûle-encens et le fort -----------
        decor()

        # Fumée d'encens (oliban du Dhofar)
        for x, y, r, a in (
            (51.6, 28.4, 1.6, 210),
            (52.8, 26.2, 2.1, 185),
            (52.2, 23.6, 2.5, 160),
            (53.8, 21.2, 3.0, 135),
            (56.2, 19.6, 3.4, 105),
            (59.0, 18.8, 3.6, 75),
        ):
            halo(x, y, r, "#FFFFFF", a)
        courbe((51.3, 30), (54, 26.4), (51.8, 23.6), QColor(255, 255, 255, 170), 0.5)
        courbe((51.8, 23.6), (50.8, 20), (56, 19.4), QColor(255, 255, 255, 130), 0.4)

        # Drapeau sur le donjon
        trait((78.8, 29), (78.8, 14.6), "#6A5A4A", 0.55)
        disque(78.8, 14.3, 0.65, 0.65, "#D9B25A")
        drapeau(79.3, 15, 13.6, 7.8)

        # 1.5 -- Corniche, lampadaires, passants et palmiers dattiers ----------
        quai = poly([(0, 62.4), (44, 62.4), (47, 64.6), (0, 69)])
        remplir(quai, degrade(62, 69, "#EBD9B4", "#C8AE84"))
        painter.save()
        rogner(quai)
        for k in range(0, 52, 4):
            trait((k, 62), (k - 4, 69), QColor(120, 90, 60, 85), 0.2)
        painter.restore()
        remplir(poly([(0, 69), (47, 64.6), (47, 66), (0, 70.8)]), "#8E7458")
        trait((0, 69), (47, 64.6), "#F3E6C8", 0.4)
        for x, y in ((14, 65.6), (28, 64.6), (42, 63.8)):
            lampadaire(x, y)
        for x, y, c in (
            (18.5, 66.4, "#B93A2E"),
            (20.8, 66.2, "#2E5E8C"),
            (37, 64.8, "#E8A33A"),
        ):
            personne(x, y, c)
        palmier(10.5, 66, 12.6, 46, 0.62)
        palmier(2.5, 71, 7, 31, 0.98)

        # 1.6 -- Boutre et barques au mouillage --------------------------------
        barque(79, 75.5, 0.62, "#1E4E86", "#D8432F")
        boutre(44, 85, 0.98)
        barque(14, 93, 0.9, "#B93A2E", "#2E8C7C")
        barque(79, 91, 1.3, "#1E6E8C", "#E8A33A")
        # Amarres vers la corniche
        courbe((21.5, 76), (14, 77), (8, 69.6), "#7A6A4A", 0.3)
        courbe((2.6, 89.6), (0.6, 82), (1.6, 70), "#7A6A4A", 0.25)

        # 1.7 -- Mouettes posées sur les barques -------------------------------
        for x, y in ((66.4, 85.4), (7.6, 89.8)):
            disque(x, y, 1.1, 0.7, "#FFFFFF")
            disque(x - 0.8, y - 0.7, 0.5, 0.45, "#FFFFFF")
            remplir(
                poly([(x + 0.6, y - 0.4), (x + 2, y), (x + 0.6, y + 0.3)]), "#8E99A4"
            )
            trait((x - 1.2, y - 0.7), (x - 1.8, y - 0.5), "#E8A33A", 0.25)

    finally:
        painter.restore()
