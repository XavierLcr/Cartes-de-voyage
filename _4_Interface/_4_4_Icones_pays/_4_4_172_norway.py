################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.172 – Norvège                                                            #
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


def draw_norway_icon(painter: QPainter, centre: QPointF, taille: float):
    """Fjord des Lofoten : rorbu sur pilotis, séchoir à morues, bateau (100 x 100)."""

    hasard = random.Random(4172)  # dessin identique à chaque affichage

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

    eau_y = 60  # ligne de flottaison du fjord

    # --- Montagnes : formes, neiges et ravines, fixées une fois pour toutes ---
    lointaines = [
        (0, 52),
        (7, 42),
        (12, 45),
        (20, 32),
        (26, 40),
        (30, 36),
        (38, 48),
        (44, 44),
        (52, 50),
        (58, 40),
        (66, 46),
        (72, 30),
        (79, 42),
        (86, 34),
        (93, 26),
        (100, 38),
        (100, eau_y),
        (0, eau_y),
    ]
    gauche = [
        (0, eau_y),
        (0, 30),
        (4, 26),
        (9, 14),
        (13, 22),
        (16, 18),
        (20, 30),
        (24, 38),
        (27, 50),
        (30, eau_y),
    ]
    droite = [
        (54, eau_y),
        (58, 48),
        (64, 40),
        (70, 32),
        (76, 24),
        (81, 11),
        (85, 19),
        (89, 13),
        (93, 24),
        (97, 18),
        (100, 26),
        (100, eau_y),
    ]
    neiges = [
        ([(17, 37), (20, 32), (23, 37), (21.2, 36), (19.6, 38.2)], 0),
        ([(69, 38), (72, 30), (75, 38), (73.2, 36.4), (71.4, 38.6)], 0),
        ([(90, 31), (93, 26), (96, 33), (94, 31.6), (92, 33.8)], 0),
        ([(5.5, 23), (9, 14), (13, 22), (11.2, 20.6), (9.5, 24.6), (8, 21.2)], 1),
        ([(77, 22), (81, 11), (85, 19), (83.2, 17.6), (81.4, 22.2), (79.2, 18.4)], 2),
        ([(86, 22), (89, 13), (93, 24), (91, 21.6), (89.2, 25.4), (87.6, 21.4)], 2),
        ([(94.4, 23.6), (97, 18), (100, 26), (98, 24), (96.4, 26.6)], 2),
    ]
    ravines = []
    for pts, haut in ((gauche, 14), (droite, 11), (lointaines, 26)):
        for _ in range(13):
            x = hasard.uniform(min(p[0] for p in pts), max(p[0] for p in pts))
            y0 = hasard.uniform(haut + 6, haut + 16)
            ravines.append((x, y0, hasard.uniform(8, 20), hasard.uniform(-2.5, 2.5)))

    def montagnes(avec_neige=True):
        # Chaîne lointaine dans la brume
        remplir(poly(lointaines), degrade(24, eau_y, "#A9BCC9", "#C9CCCD"))
        # Massifs proches : la face tournée vers le soleil est dorée
        remplir(poly(gauche), degrade_x(0, 30, "#4A627C", "#6A8299", "#C2A593"))
        remplir(poly(droite), degrade_x(54, 100, "#C2A593", "#6E869C", "#475E78"))
        for pts, n in ((gauche, 0), (droite, 1)):
            path = poly(pts)
            painter.save()
            painter.setClipPath(path, Qt.ClipOperation.IntersectClip)
            for x, y0, long, dx in ravines[n * 13 : (n + 1) * 13]:
                trait((x, y0), (x + dx, y0 + long), QColor(28, 44, 64, 95), 0.45)
                trait(
                    (x + 0.6, y0),
                    (x + 0.6 + dx, y0 + long),
                    QColor(255, 225, 200, 55),
                    0.25,
                )
            painter.restore()
        for pts, cote in (neiges if avec_neige else []):
            if cote == 0:
                remplir(poly(pts), "#F2E7E0")
            else:
                remplir(
                    poly(pts),
                    degrade_x(
                        min(p[0] for p in pts),
                        max(p[0] for p in pts),
                        "#FFF1E4" if cote == 2 else "#C7D4E8",
                        "#C7D4E8" if cote == 2 else "#FFF1E4",
                    ),
                )

    def drapeau(x0, y0, largeur, hauteur, phase=0.0):
        """Drapeau norvégien qui flotte vers la droite."""

        def pt(u, v):
            amp = 0.9 * (u / 22) * hauteur / 8
            return (
                x0 + u * largeur / 22,
                y0 + v * hauteur / 16 + amp * math.sin(u * 0.5 + phase),
            )

        def rect(u0, u1, v0, v1, couleur):
            haut = [pt(u0 + (u1 - u0) * k / 8, v0) for k in range(9)]
            bas = [pt(u1 - (u1 - u0) * k / 8, v1) for k in range(9)]
            remplir(poly(haut + bas), couleur)

        rect(0, 22, 0, 16, "#BA0C2F")
        rect(6, 10, 0, 16, "#FFFFFF")
        rect(0, 22, 6, 10, "#FFFFFF")
        rect(7, 9, 0, 16, "#00205B")
        rect(0, 22, 7, 9, "#00205B")

    painter.save()

    try:

        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        # 1.1 -- Ciel du soleil de minuit --------------------------------------
        painter.fillRect(
            QRectF(0, 0, 100, 100),
            degrade(0, eau_y, "#A8CCE0", "#E4E6E2", "#FFE2B4", "#FFC993"),
        )
        sx, sy = 40, 47
        halo(sx, sy, 40, "#FFD9A0", 230)
        halo(sx, sy, 14, "#FFF1CC", 240)
        disque(sx, sy, 3.6, 3.6, "#FFFBEA")
        for x, y, w, a in (
            (8, 12, 26, 110),
            (60, 8, 24, 90),
            (70, 38, 22, 80),
            (18, 40, 16, 100),
        ):
            disque(x + w / 2, y, w / 2, 0.8, QColor(255, 236, 222, a))
            disque(x + w * 0.45, y - 0.5, w * 0.3, 0.5, QColor(255, 255, 255, a))

        # 1.2 -- Fjord : eau et reflet des montagnes ---------------------------
        painter.fillRect(
            QRectF(0, eau_y, 100, 100 - eau_y),
            degrade(eau_y, 100, "#F3D2A8", "#9FC0C2", "#4F8798", "#2F5E74"),
        )
        painter.save()
        painter.setClipRect(QRectF(0, eau_y, 100, 100 - eau_y))
        painter.translate(0, eau_y)
        painter.scale(1, -0.62)
        painter.translate(0, -eau_y)
        painter.setOpacity(0.45)
        montagnes(avec_neige=False)
        painter.restore()
        # Voile d'eau et ondulations qui brisent le reflet
        painter.fillRect(
            QRectF(0, eau_y, 100, 14),
            degrade(
                eau_y, eau_y + 14, QColor(250, 215, 175, 120), QColor(110, 160, 175, 40)
            ),
        )
        y, pas = eau_y + 0.8, 0.9
        while y < 100:
            for _ in range(5):
                x = hasard.uniform(-8, 100)
                trait(
                    (x, y),
                    (x + hasard.uniform(5, 20), y),
                    QColor(52, 104, 124, 130),
                    0.28 + (y - eau_y) * 0.01,
                )
            y += pas
            pas *= 1.1
        # Colonne de lumière du soleil
        colonne = QLinearGradient(0, eau_y, 0, 100)
        colonne.setColorAt(0, QColor(255, 240, 200, 200))
        colonne.setColorAt(1, QColor(255, 240, 200, 0))
        remplir(
            poly([(sx - 4, eau_y), (sx + 4, eau_y), (sx + 13, 100), (sx - 13, 100)]),
            colonne,
        )
        for _ in range(26):
            x = hasard.uniform(sx - 11, sx + 11)
            y = hasard.uniform(eau_y + 1, 92)
            trait(
                (x, y),
                (x + hasard.uniform(1.2, 4), y),
                QColor(255, 252, 232, 200),
                0.25,
            )

        # 1.3 -- Montagnes et rivage lointain ----------------------------------
        montagnes()
        # Versants verts en pied de falaise, petites maisons rouges au loin
        remplir(
            forme(
                (0, eau_y),
                (0, 55.5),
                (14, 56.8, 28, 56),
                (42, 57.4, 56, 56.4),
                (76, 57.8, 100, 55.6),
                (100, eau_y),
            ),
            degrade(55, eau_y, "#8A8C58", "#6E7C4C"),
        )
        for x, y in (
            (6, 58.2),
            (10.5, 57.2),
            (35, 57.8),
            (62, 57.6),
            (66.5, 57.0),
            (90, 57.4),
        ):
            painter.fillRect(QRectF(x, y, 1.9, 1.3), QColor("#A94F43"))
            remplir(poly([(x - 0.2, y), (x + 0.95, y - 0.9), (x + 2.1, y)]), "#4A4A4C")
        brume = QLinearGradient(0, 52, 0, eau_y + 1)
        brume.setColorAt(0, QColor(255, 240, 225, 0))
        brume.setColorAt(1, QColor(255, 240, 225, 140))
        painter.fillRect(QRectF(0, 52, 100, 10), brume)

        # 1.4 -- Rivage de gauche et séchoir à morues (hjell) ------------------
        remplir(
            forme(
                (0, 62),
                (10, 62.4, 20, 66),
                (30, 70.5, 36, 77),
                (30, 82),
                (14, 83, 0, 86),
            ),
            degrade(62, 86, "#8E9A5C", "#6A7A48", "#55623B"),
        )
        remplir(
            forme((0, 80), (16, 79.4, 31, 79.6), (30, 82), (14, 83.2, 0, 86)),
            degrade(79, 86, "#7B7768", "#4F4C44"),
        )
        for _ in range(38):
            x = hasard.uniform(0, 32)
            y = 63 + x * 0.1 + hasard.uniform(0, 14)
            disque(
                x,
                y,
                hasard.uniform(0.5, 1.1),
                hasard.uniform(0.3, 0.6),
                hasard.choice(("#A7B26A", "#7A8A4C", "#B9B07A")),
            )

        def hjell(x, sol, h, l):
            """Portique en bois, avec ses morues pendues par paires."""
            for dx in (-l / 2, l / 2):
                trait((x + dx, sol), (x + dx * 0.55, sol - h), "#6B4E36", 0.9 * h / 20)
            for k, frac in enumerate((0.45, 0.75, 1.0)):
                ya = sol - h * frac
                half = l / 2 * (1 - 0.45 * frac)
                trait((x - half, ya), (x + half, ya), "#7D5C40", 0.7 * h / 20)
            return None

        for x, sol, h, l in ((6, 78.5, 26, 9), (18, 75.4, 21, 7.4), (28, 72.8, 17, 6)):
            hjell(x, sol, h, l)

        # Rails continus et morues séchées : quelques paires, bien visibles
        def morue(x, y, k, angle):
            """Morue pendue par la queue : corps clair, ventre ouvert, tête en bas."""
            painter.save()
            painter.translate(x, y)
            painter.rotate(angle)
            corps = forme(
                (-0.3 * k, 0),
                (0.3 * k, 0),
                (0.9 * k, 1.3 * k, 1.05 * k, 2.8 * k),
                (1.1 * k, 4.4 * k, 0.6 * k, 5.5 * k),
                (0, 6.1 * k, -0.6 * k, 5.5 * k),
                (-1.1 * k, 4.4 * k, -1.05 * k, 2.8 * k),
                (-0.9 * k, 1.3 * k, -0.3 * k, 0),
            )
            remplir(
                corps, degrade_x(-1.1 * k, 1.1 * k, "#F3E6C6", "#E2D0A6", "#B9A47A")
            )
            # Ventre ouvert, arête centrale et œil
            trait((0, 0.8 * k), (0, 5.0 * k), QColor(150, 120, 80, 150), 0.32 * k)
            for dy in (1.6, 2.6, 3.6):
                trait(
                    (-0.5 * k, dy * k),
                    (0.5 * k, (dy + 0.25) * k),
                    QColor(160, 130, 90, 90),
                    0.16 * k,
                )
            disque(0.32 * k, 5.0 * k, 0.17 * k, 0.17 * k, "#3A2E24")
            # Queue
            trait((-0.5 * k, -0.7 * k), (0, 0.1 * k), "#CDB98E", 0.3 * k)
            trait((0.5 * k, -0.7 * k), (0, 0.1 * k), "#CDB98E", 0.3 * k)
            painter.restore()

        for (xa, ya), (xb, yb), positions, k in (
            ((4, 52.6), (30, 55.8), (0.1, 0.33, 0.57, 0.82), 1.0),
            ((3, 60.6), (29, 61.2), (0.2, 0.47, 0.74), 0.9),
        ):
            trait((xa, ya), (xb, yb), "#8A6A4A", 0.7)
            for t in positions:
                fx, fy = xa + (xb - xa) * t, ya + (yb - ya) * t
                kk = k * (1.05 - 0.3 * t)
                trait((fx, fy), (fx, fy + 0.8), "#6B4E36", 0.3)
                morue(fx - 0.2, fy + 0.5, kk, 9)
                morue(fx + 0.2, fy + 0.5, kk, -9)
                disque(fx, fy + 0.3, 0.35, 0.35, "#6B4E36")

        # 1.5 -- Pilotis, quai et reflets du rorbu -----------------------------
        # Reflet rouge de la cabane dans l'eau
        reflet_rorbu = QLinearGradient(0, 80, 0, 91)
        reflet_rorbu.setColorAt(0, QColor(150, 56, 46, 140))
        reflet_rorbu.setColorAt(1, QColor(150, 56, 46, 0))
        remplir(poly([(44, 80), (82, 80), (80, 92), (46, 92)]), reflet_rorbu)
        for x in (38, 50, 62, 74, 86):
            trait((x, 72), (x - 0.2, 80), "#5E4632", 1.5)
            courbe((x, 80), (x + 0.4, 83), (x - 0.2, 87), QColor(60, 44, 32, 130), 1.0)
        # Contreventement entre les pilotis
        for x in (38, 50, 62, 74):
            trait((x, 73), (x + 12, 79.6), QColor(70, 52, 36, 200), 0.5)
        remplir(poly([(34, 72), (96, 72), (96, 73.4), (34, 73.4)]), "#3E2E22")

        # 1.6 -- Plateforme de bois, sous toute la cabane ----------------------
        quai = poly([(37, 59.6), (85, 59.6), (96, 72), (34, 72)])
        remplir(quai, degrade(59, 72, "#A57C54", "#D6AE80"))
        painter.save()
        painter.setClipPath(quai, Qt.ClipOperation.IntersectClip)
        for k in range(-10, 11):
            trait(
                (61 + k * 2.4, 59.6), (65 + k * 3.2, 72), QColor(90, 62, 40, 150), 0.22
            )
        painter.restore()
        trait((37, 59.6), (85, 59.6), "#8A6A48", 0.5)
        trait((34, 72), (96, 72), "#7A5A3A", 0.6)
        # Ombre portée de la cabane sur le plancher
        remplir(
            poly([(53, 64.2), (79.5, 64.2), (81.5, 66.4), (51.5, 66.4)]),
            QColor(50, 30, 20, 105),
        )
        remplir(
            poly([(54, 64.2), (41, 60.7), (39.4, 61.4), (52, 66)]),
            QColor(50, 30, 20, 90),
        )

        # 1.7 -- Rorbu : cabane rouge de pêcheur, vue d'angle ------------------
        # Mur latéral (dans l'ombre)
        remplir(
            poly([(54, 64.2), (41, 60.7), (41, 44.2), (54, 47.7)]),
            degrade_x(41, 54, "#6E2923", "#85332B"),
        )
        painter.save()
        painter.setClipPath(
            poly([(54, 64.2), (41, 60.7), (41, 44.2), (54, 47.7)]),
            Qt.ClipOperation.IntersectClip,
        )
        for k in range(1, 14):
            t = k / 14
            x = 54 - 13 * t
            trait(
                (x, 64.2 - 3.5 * t), (x, 47.7 - 3.5 * t), QColor(40, 14, 12, 110), 0.25
            )
        painter.restore()
        # Façade éclairée par le soleil
        remplir(
            poly([(54, 64.2), (78, 64.2), (78, 47.7), (66, 36.4), (54, 47.7)]),
            degrade_x(54, 78, "#C14B3E", "#B2403A", "#9C3630"),
        )
        painter.save()
        painter.setClipPath(
            poly([(54, 64.2), (78, 64.2), (78, 47.7), (66, 36.4), (54, 47.7)]),
            Qt.ClipOperation.IntersectClip,
        )
        x = 55.2
        while x < 78:
            trait((x, 36), (x, 65), QColor(70, 20, 18, 90), 0.2)
            trait((x + 0.25, 36), (x + 0.25, 65), QColor(255, 190, 160, 50), 0.15)
            x += 1.5
        painter.restore()
        # Soubassement en pierre : la cabane repose sur le plancher
        remplir(poly([(54, 64.2), (78, 64.2), (78, 63.1), (54, 63.1)]), "#4B3B35")
        remplir(poly([(54, 64.2), (41, 60.7), (41, 59.6), (54, 63.1)]), "#3A2C27")

        # Chaînages d'angle blancs
        trait((54.2, 64.2), (54.2, 47.9), "#F4ECDC", 0.9)
        trait((77.8, 64.2), (77.8, 47.9), "#F4ECDC", 0.9)
        trait((54, 51), (78, 51), QColor(255, 255, 255, 0), 0.1)

        def vitre(x0, y0, x1, y1):
            remplir(
                poly(
                    [
                        (x0 - 0.8, y0 - 0.8),
                        (x1 + 0.8, y0 - 0.8),
                        (x1 + 0.8, y1 + 0.8),
                        (x0 - 0.8, y1 + 0.8),
                    ]
                ),
                "#F4ECDC",
            )
            remplir(
                poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]),
                degrade(y0, y1, "#FFE5A0", "#F6B85E"),
            )
            trait(((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1), "#F4ECDC", 0.45)
            trait((x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2), "#F4ECDC", 0.45)
            halo((x0 + x1) / 2, (y0 + y1) / 2, 6, "#FFD27A", 80)

        vitre(66.2, 52.4, 72.2, 59.2)
        vitre(63.6, 40.4, 68.4, 45.4)
        # Porte
        remplir(
            poly([(56.4, 64.2), (56.4, 52.2), (62.2, 52.2), (62.2, 64.2)]), "#F4ECDC"
        )
        remplir(poly([(57.2, 64.2), (57.2, 53), (61.4, 53), (61.4, 64.2)]), "#4C5C70")
        trait((59.3, 53), (59.3, 64.2), "#F4ECDC", 0.4)
        disque(60.5, 58.6, 0.35, 0.35, "#E8C25A")
        # Fenêtres du mur latéral
        for t0, t1 in ((0.22, 0.46), (0.58, 0.82)):

            def side(t, h):
                return (54 - 13 * t, 64.2 - 3.5 * t - h)

            remplir(
                poly(
                    [
                        side(t0 - 0.03, 5.6),
                        side(t0 - 0.03, 12.2),
                        side(t1 + 0.03, 12.2),
                        side(t1 + 0.03, 5.6),
                    ]
                ),
                "#DAD0BE",
            )
            remplir(
                poly([side(t0, 6.2), side(t0, 11.6), side(t1, 11.6), side(t1, 6.2)]),
                degrade(46, 56, "#F7CF84", "#D69A4C"),
            )
            tm = (t0 + t1) / 2
            trait(side(tm, 6.2), side(tm, 11.6), "#DAD0BE", 0.35)
            trait(side(t0, 8.9), side(t1, 8.9), "#DAD0BE", 0.35)
        # Filet de pêche et flotteurs sur le mur latéral
        for k in range(8):
            t = 0.06 + k * 0.025
            trait(
                (54 - 13 * t, 63 - 3.5 * t),
                (54 - 13 * (t + 0.18), 49 - 3.5 * (t + 0.18)),
                QColor(220, 230, 200, 130),
                0.18,
            )
        for t in (0.1, 0.17, 0.24):
            disque(54 - 13 * t, 63.4 - 3.5 * t, 0.7, 0.7, "#F2742E")

        # Toit : ardoise sombre, bord de rive blanc
        remplir(
            poly([(52.4, 48.2), (66, 35), (53, 31.5), (39.4, 44.7)]),
            degrade_x(39, 66, "#4A5058", "#6B727A"),
        )
        painter.save()
        painter.setClipPath(
            poly([(52.4, 48.2), (66, 35), (53, 31.5), (39.4, 44.7)]),
            Qt.ClipOperation.IntersectClip,
        )
        for k in range(1, 8):
            f = k / 8
            trait(
                (52.4 - 13 * f * 0.9, 48.2 - 3.5 * f * 0.9 - 1.0 * f),
                (66 - 13 * f * 0.9, 35 - 3.5 * f * 0.9 + 0.3 * f),
                QColor(25, 28, 32, 90),
                0.2,
            )
        painter.restore()
        trait((52.2, 48.6), (66, 35.1), "#F4ECDC", 1.5)
        trait((66, 35.1), (79.8, 48.6), "#F4ECDC", 1.5)
        trait((66, 35), (53, 31.5), "#C9D0D8", 0.6)
        # Cheminée et fumée
        remplir(poly([(57.6, 35), (57.6, 29.6), (60.6, 30.3), (60.6, 35.6)]), "#D8CBB8")
        remplir(poly([(57.2, 29.6), (60.9, 30.3), (60.9, 31), (57.2, 30.3)]), "#4A5058")
        for dx, dy, r, a in (
            (-0.8, -3, 1.2, 150),
            (-2.8, -5.4, 1.7, 110),
            (-5.4, -7.4, 2.2, 80),
        ):
            disque(59 + dx, 29.5 + dy, r * 1.3, r, QColor(250, 244, 238, a))

        # Cabane : bouées et caisses à poissons sur la plateforme
        for x, y, c in (
            (47.6, 63.4, "#E8B63A"),
            (49.6, 63.2, "#3F7CBB"),
            (48.6, 61.6, "#E8B63A"),
        ):
            painter.fillRect(QRectF(x - 1.0, y - 1.1, 2.0, 1.5), QColor(c))
        for x in (81.6, 83.8):
            disque(x, 63.4, 0.9, 0.9, "#F2742E")
        painter.fillRect(QRectF(79.5, 61.4, 5.2, 2.2), QColor("#5C7E92"))
        painter.fillRect(QRectF(79.8, 59.4, 4.6, 2.0), QColor("#E8B63A"))

        # Garde-corps de la plateforme
        trait((38, 69.6), (92, 69.6), "#F4ECDC", 0.6)
        for x in range(40, 93, 6):
            trait((x, 69.6), (x, 72), "#F4ECDC", 0.55)

        # 1.8 -- Mât et drapeau norvégien --------------------------------------
        trait((86.5, 70), (86.5, 39), "#F4ECDC", 0.7)
        disque(86.5, 38.6, 0.8, 0.8, "#E8C25A")
        drapeau(87.2, 39.4, 12.5, 9.2, 0.6)

        # 1.9 -- Bateau de pêche -----------------------------------------------
        painter.save()
        painter.translate(28, 91.5)
        painter.scale(1.0, 1.0)
        # Reflet et sillage
        disque(0, 2.6, 17, 1.0, QColor(20, 60, 80, 120))
        trait((-18, 1.5), (-26, 2.0), QColor(255, 255, 255, 150), 0.4)
        # Coque (proue à gauche)
        remplir(
            forme((-16, -3.4), (15, -3.4), (13, 2.2), (-11, 2.2), (-15, -1)),
            degrade(-4, 2.4, "#F6EEDE", "#F6EEDE"),
        )
        remplir(forme((-14.8, -1), (-11, 2.2), (13, 2.2), (14.2, -1)), "#2A4C7A")
        remplir(
            poly([(-14.9, -1.2), (14.3, -1.2), (14.2, -0.3), (-14.7, -0.3)]), "#C0392B"
        )
        remplir(forme((-17.6, -5), (-16, -3.4), (-14, -1), (-15.6, -3.6)), "#F6EEDE")
        # Timonerie
        remplir(poly([(-3, -3.4), (-3, -9), (5.4, -9), (6.4, -3.4)]), "#FFFFFF")
        remplir(poly([(-3, -9), (5.4, -9), (6.4, -10), (-4, -10)]), "#D9A441")
        for x in (-2.2, 0.8, 3.6):
            remplir(
                poly([(x, -5.6), (x, -8.2), (x + 2, -8.2), (x + 2, -5.6)]),
                degrade(-8, -5, "#FFE08A", "#F1A94E"),
            )
        # Mât, antenne, feu et fanion
        trait((1.2, -10), (1.2, -17), "#6B4E36", 0.6)
        trait((-1.6, -14.5), (4, -14.5), "#6B4E36", 0.4)
        disque(1.2, -17.2, 0.5, 0.5, "#FFD27A")
        halo(1.2, -17.2, 3, "#FFD27A", 120)
        remplir(poly([(1.4, -16.8), (5.4, -16), (1.4, -15)]), "#BA0C2F")
        # Poulie et caisses à l'arrière
        trait((9, -3.4), (11.6, -9.6), "#6B4E36", 0.6)
        painter.fillRect(QRectF(7, -5.6, 3, 2.2), QColor("#E8B63A"))
        painter.fillRect(QRectF(10.2, -5.2, 2.6, 1.8), QColor("#3F7CBB"))
        # Mouette sur la proue
        disque(-16.6, -6.4, 0.7, 0.55, "#FFFFFF")
        disque(-17.2, -6.7, 0.35, 0.3, "#FFFFFF")
        painter.restore()

        # 1.10 -- Rochers du premier plan et mouettes --------------------------
        remplir(
            forme((72, 100), (76, 94, 84, 93), (90, 91.4, 100, 92), (100, 100)),
            degrade(91, 100, "#6A6A64", "#35363A"),
        )
        remplir(
            forme((78, 100), (81, 96, 87, 95.4), (94, 94.4, 100, 95), (100, 100)),
            degrade(94, 100, "#53534E", "#2A2B2F"),
        )
        for x, y in ((80, 94.6), (86, 93.2), (92, 93.4)):
            trait((x, y), (x + 1.2, y - 0.9), "#C7C8C0", 0.35)
        for x in (88, 92, 96):
            courbe((x, 100), (x + 0.6, 97), (x + 1.4, 95.4), "#3F6F3A", 0.5)
        for x, y, e in ((20, 22, 1.0), (28, 17, 0.8), (14, 17, 0.7)):
            courbe((x - 2 * e, y), (x - 1 * e, y - 1.3 * e), (x, y), "#5A6A74", 0.4)
            courbe((x, y), (x + 1 * e, y - 1.3 * e), (x + 2 * e, y), "#5A6A74", 0.4)

    finally:
        painter.restore()
