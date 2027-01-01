################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.188 – Qatar                                                              #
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


def draw_qatar_icon(painter: QPainter, centre: QPointF, taille: float):
    """Musée d'art islamique et tours de Doha au couchant, boutre au premier plan (100 x 100)."""

    hasard = random.Random(4188)  # dessin identique à chaque affichage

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

    def lagune(x, y, rx, ry, couleur, alpha=170):
        """Nuage ou nappe lumineuse : halo aplati."""
        painter.save()
        painter.translate(x, y)
        painter.scale(1, ry / rx)
        halo(0, 0, rx, couleur, alpha)
        painter.restore()

    def drapeau(x0, y0, l, h):
        """Drapeau grenat à bande blanche dentelée de neuf pointes, qui flotte (11:28)."""

        def pt(u, v):
            return (
                x0 + u * l / 28,
                y0 + v * h / 11 + 0.6 * (u / 28) * math.sin(u * 0.45),
            )

        n = 12
        haut = [pt(28 * k / n, 0) for k in range(n + 1)]
        bas = [pt(28 - 28 * k / n, 11) for k in range(n + 1)]
        remplir(poly(haut + bas), "#8A1538")
        pas = 11 / 9
        blanc = [pt(0, 0)]
        for k in range(9):
            blanc.append(pt(7, k * pas))
            blanc.append(pt(11, (k + 0.5) * pas))
        blanc += [pt(7, 11), pt(0, 11)]
        remplir(poly(blanc), "#FFFFFF")

    def palmier(x0, y0, x1, y1, s):
        sens = 1 if x1 > x0 else -1
        tronc = forme(
            (x0 - 1.5 * s, y0),
            (x0 + sens * 2, (y0 + y1) / 2, x1 - 0.8, y1),
            (x1 + 0.8, y1),
            (x0 + sens * 2 + 1, (y0 + y1) / 2, x0 + 1.5 * s, y0),
        )
        remplir(
            tronc, degrade_x(min(x0, x1) - 2, max(x0, x1) + 2, "#8E6F4D", "#5C4533")
        )
        for k in range(1, 8):
            t = k / 8
            xt = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * (x0 + sens * 2) + t * t * x1
            yt = y0 + (y1 - y0) * t
            trait((xt - 1.1 * s, yt), (xt + 1.1 * s, yt - 0.4), "#4A3728", 0.3)
        for angle, long, couleur in (
            (200, 14, "#3C7A3E"),
            (-20, 14, "#3C7A3E"),
            (235, 12, "#4F904A"),
            (-55, 12, "#4F904A"),
            (180, 10, "#2F6A38"),
            (10, 10, "#2F6A38"),
            (270, 9, "#5BA054"),
        ):
            a = math.radians(angle)
            fin = (
                x1 + long * s * math.cos(a),
                y1
                + long * s * math.sin(a) * 0.55
                + (long * s * 0.55 if math.cos(a) else 0),
            )
            milieu = ((x1 + fin[0]) / 2, min(y1, fin[1]) - long * s * 0.25)
            nx, ny = -math.sin(a), math.cos(a)
            w = 2.3 * s
            remplir(
                forme(
                    (x1, y1),
                    (milieu[0] + nx * w, milieu[1] + ny * w, fin[0], fin[1]),
                    (milieu[0] - nx * w, milieu[1] - ny * w, x1, y1),
                ),
                couleur,
            )

    def fenetres(x0, x1, y0, y1, rr, dense=0.3, alpha=210):
        """Fenêtres allumées, semées au hasard sur une façade."""
        y = y0 + 1.0
        while y < y1 - 0.6:
            x = x0 + 0.7
            while x < x1 - 0.8:
                if rr.random() < dense:
                    painter.fillRect(
                        QRectF(x, y, 0.55, 0.75), QColor(255, 214, 130, alpha)
                    )
                x += 1.2
            y += 1.5

    def cube(x, yb, w, h, dx, dy, face, droite, dessus):
        yt = yb - h
        remplir(
            poly([(x, yt), (x + w, yt), (x + w + dx, yt + dy), (x + dx, yt + dy)]),
            dessus,
        )
        remplir(
            poly(
                [(x + w, yt), (x + w + dx, yt + dy), (x + w + dx, yb + dy), (x + w, yb)]
            ),
            droite,
        )
        remplir(poly([(x, yb), (x, yt), (x + w, yt), (x + w, yb)]), face)

    def boutre(x, y, s):
        """Boutre traditionnel à voile latine, proue à gauche."""
        painter.save()
        painter.translate(x, y)
        painter.scale(s, s)
        disque(0, 4.2, 30, 1.6, QColor(10, 20, 60, 130))
        # Voile latine, éclairée par le couchant
        voile = poly([(-22, -27), (14, -9), (-22, -9.5)])
        remplir(voile, degrade_x(-22, 14, "#FFF0D0", "#F2C890"))
        painter.save()
        painter.setClipPath(voile, Qt.ClipOperation.IntersectClip)
        for k in range(1, 7):
            yy = -9.5 - k * 2.5
            trait(
                (-22, yy),
                (14 - k * 0.2, yy + 0.5 + k * 0.6),
                QColor(150, 110, 70, 70),
                0.2,
            )
        painter.restore()
        trait((-22, -27), (14, -9), "#6A4A2A", 0.8)
        trait((-4, -7), (-4, -17.5), "#6A4A2A", 0.7)
        trait((-22, -27), (-27, -10), QColor(60, 40, 20, 150), 0.18)
        trait((14, -9), (25, -8.6), QColor(60, 40, 20, 150), 0.18)
        # Coque en bois, étrave haute
        remplir(
            forme(
                (-27, -10),
                (-24, -3, -14, 1.8),
                (-2, 5, 14, 3),
                (22, 1.4, 25.4, -6.4),
                (26, -8.4),
                (22, -6.2),
                (-14, -6.8),
                (-20, -8.4, -27, -10),
            ),
            degrade(-10, 5, "#8A5A34", "#5A361E", "#34200F"),
        )
        courbe((-24, -4.2), (0, -1.6), (24.6, -5), "#F2E2BE", 0.8)
        courbe((-20, 0.2), (0, 3.4), (20, 0.6), "#8A2A2A", 0.7)
        for k in range(8):
            xx = -18 + k * 5.4
            trait((xx, -6.2), (xx, -4.8), QColor(40, 24, 12, 120), 0.25)
        # Cabine d'arrière et bastingage
        remplir(poly([(13, -6.4), (13, -11), (22, -11), (22, -6.2)]), "#B88A56")
        remplir(poly([(12.4, -11), (22.8, -11), (22.2, -12), (13, -12)]), "#6A4A2A")
        painter.fillRect(QRectF(15, -9.6, 2.2, 2.6), QColor("#2A1E18"))
        painter.fillRect(QRectF(18.6, -9.6, 2.2, 2.6), QColor("#2A1E18"))
        # Mât de pavillon à l'arrière
        trait((25.4, -8.6), (25.4, -23), "#6A4A2A", 0.5)
        painter.restore()

    def boutre_lointain(x, y, s):
        """Silhouette de boutre à l'horizon."""
        painter.save()
        painter.translate(x, y)
        painter.scale(s, s)
        remplir(poly([(-22, -27), (14, -9), (-22, -9.5)]), QColor(70, 56, 100, 230))
        remplir(
            forme(
                (-27, -10),
                (-24, -3, -14, 1.8),
                (-2, 5, 14, 3),
                (22, 1.4, 25.4, -6.4),
                (-14, -6.8),
                (-20, -8.4, -27, -10),
            ),
            QColor(40, 34, 70, 240),
        )
        painter.restore()

    def tour(x, l, h, base, rr, clair=True, fen=0.3):
        """Immeuble de la skyline : silhouette violette, flanc droit doré."""
        yb = 52
        remplir(
            poly([(x, yb), (x, yb - h), (x + l, yb - h), (x + l, yb)]),
            degrade_x(x, x + l, "#3C3B6C", base, "#C98A62"),
        )
        if fen > 0:
            fenetres(x, x + l - 0.6, yb - h, yb, rr, fen, 190)

    def skyline():
        """Les tours de West Bay, dessinées deux fois (reflet)."""
        rr = random.Random(1888)
        # Rangée lointaine, voilée
        for k in range(14):
            x = 36 + k * 4.6 + rr.uniform(-1, 1)
            h = rr.uniform(6, 16) * (0.45 if x < 58 else 1.0)
            remplir(
                poly([(x, 52), (x, 52 - h), (x + 3.4, 52 - h), (x + 3.4, 52)]),
                QColor(130, 100, 150, 170),
            )
        # Petits immeubles de la baie
        for x, l, h in (
            (38, 4, 5),
            (42, 3.5, 6.5),
            (45.6, 3.5, 4),
            (49, 4, 8),
            (53, 3.2, 12),
            (62, 4, 16),
            (66, 3.5, 22),
            (70, 3.4, 13),
            (82, 4, 15),
            (86, 3.6, 19),
            (97, 4, 14),
        ):
            tour(x, l, h, "#4A4880", rr)
        # Tour inclinée, toit coupé en biais
        x, l, h = 56.4, 5, 30
        remplir(
            poly([(x, 52), (x, 52 - h + 4), (x + l, 52 - h), (x + l, 52)]),
            degrade_x(x, x + l, "#3C3B6C", "#4E4A82", "#D08C60"),
        )
        fenetres(x, x + l - 0.6, 52 - h + 3, 52, rr, 0.3, 190)
        # Burj Doha : cylindre à résille de losanges, sommet arrondi
        c, h = 77, 36
        top = 52 - h
        cyl = QPainterPath()
        cyl.setFillRule(Qt.FillRule.WindingFill)
        cyl.addRect(QRectF(c - 3.5, top + 2.4, 7, h - 2.4))
        cyl.addEllipse(QPointF(c, top + 2.4), 3.5, 2.6)
        remplir(cyl, degrade_x(c - 3.5, c + 3.5, "#35345F", "#4F4B82", "#E0A070"))
        painter.save()
        painter.setClipPath(cyl, Qt.ClipOperation.IntersectClip)
        yk = top - 7
        while yk < 52:
            trait((c - 3.5, yk), (c + 3.5, yk + 7), QColor(255, 220, 170, 70), 0.22)
            trait((c - 3.5, yk + 7), (c + 3.5, yk), QColor(20, 18, 50, 120), 0.22)
            yk += 3.5
        painter.restore()
        # Tour Tornado : silhouette en sablier
        c, h = 91, 30
        remplir(
            forme(
                (c - 3.4, 52),
                (c - 1.5, 52 - h * 0.45, c - 1.7, 52 - h * 0.55),
                (c - 3.6, 52 - h * 0.8, c - 3.4, 52 - h * 0.97),
                (c, 52 - h * 1.06, c + 3.4, 52 - h * 0.97),
                (c + 3.6, 52 - h * 0.8, c + 1.7, 52 - h * 0.55),
                (c + 1.5, 52 - h * 0.45, c + 3.4, 52),
            ),
            degrade_x(c - 3.5, c + 3.5, "#3A396A", "#504C84", "#D8946A"),
        )
        # Antenne de la tour inclinée
        trait((61.4, 22), (61.4, 17.4), QColor(60, 50, 90, 200), 0.3)

    def musee():
        """Musée d'art islamique : cubes de pierre claire, îlot et palmiers."""
        # Îlot et quai
        remplir(
            forme(
                (-2, 72),
                (-2, 65.5),
                (12, 64.4, 26, 65),
                (36, 65.5, 41, 68.6),
                (38, 71, 28, 71.4),
                (14, 72.6, -2, 72),
            ),
            degrade(64, 72, "#E4D4B4", "#B8A582"),
        )
        painter.fillRect(QRectF(-2, 69.6, 42, 1.6), QColor(120, 100, 72, 160))
        disque(20, 66.2, 17, 0.8, QColor(60, 40, 60, 90))
        face = degrade_x(6, 30, "#E4D4B6", "#F4E6CC")
        droite_clair = degrade(40, 66, "#F6BE80", "#D98A52")
        dessus = QColor("#FCE8BE")
        # Gradins, du plus large au plus étroit
        cube(6, 65.4, 24, 9, 4.2, -2.4, face, droite_clair, dessus)
        cube(10, 56.4, 16, 8, 3.4, -1.9, face, droite_clair, dessus)
        cube(14, 48.4, 9.4, 11, 2.6, -1.5, face, droite_clair, dessus)
        cube(13.4, 37.4, 10.6, 1.2, 2.6, -1.5, "#D6C4A2", "#D98A52", "#FCE8BE")
        # Trame géométrique légère sur les façades
        for x0, x1, y0, y1 in (
            (6, 30, 56.4, 65.4),
            (10, 26, 48.4, 56.4),
            (14, 23.4, 37.4, 48.4),
        ):
            painter.save()
            painter.setClipRect(
                QRectF(x0, y0, x1 - x0, y1 - y0), Qt.ClipOperation.IntersectClip
            )
            xx = x0
            while xx < x1:
                trait((xx, y0), (xx, y1), QColor(120, 96, 64, 30), 0.15)
                xx += 1.6
            yy = y0
            while yy < y1:
                trait((x0, yy), (x1, yy), QColor(120, 96, 64, 24), 0.15)
                yy += 1.6
            painter.restore()
        # Grande baie vitrée de la tour, fenêtres et porte d'entrée
        remplir(
            poly([(17.4, 38.8), (17.4, 47.4), (19.9, 47.4), (19.9, 38.8)]),
            degrade(38, 48, "#26325E", "#5A78A8"),
        )
        trait((18.6, 38.8), (18.6, 47.4), QColor(255, 220, 170, 90), 0.2)
        for y in (51.0, 53.4):
            painter.fillRect(QRectF(12.4, y, 12, 0.9), QColor("#2C3868"))
        for y in (59.0, 61.0):
            painter.fillRect(QRectF(8, y, 20, 0.9), QColor("#2C3868"))
        remplir(
            poly([(15.4, 65.4), (15.4, 58.0), (22.4, 58.0), (22.4, 65.4)]),
            degrade(58, 65.4, "#2C3868", "#6A82B0"),
        )
        trait((18.9, 58.0), (18.9, 65.4), QColor(255, 255, 255, 80), 0.2)
        # Flèche au sommet de la tour
        trait((19, 36.0), (19, 31.0), "#C9B48A", 0.45)
        disque(19, 30.6, 0.5, 0.5, "#F6E2B0")
        # Palmiers de l'îlot
        palmier(3, 68.5, 4.2, 55, 0.75)
        palmier(37, 69, 38.8, 56, 0.75)
        palmier(33, 70, 34, 60, 0.55)

    painter.save()

    try:

        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        # 1.1 -- Ciel du couchant sur le Golfe ---------------------------------
        painter.fillRect(
            QRectF(0, 0, 100, 100),
            degrade(0, 52, "#26357C", "#5A5AA2", "#C8789E", "#FFA868", "#FFD898"),
        )
        halo(46, 42, 30, "#FFC878", 190)
        disque(46, 42, 5.6, 5.6, "#FFF0C0")
        for x, y, rx, ry, c in (
            (14, 16, 16, 1.4, "#E89AA8"),
            (30, 23, 18, 1.2, "#F8B090"),
            (74, 14, 18, 1.3, "#C88AB0"),
            (84, 27, 16, 1.2, "#FFB888"),
            (60, 33, 12, 1.0, "#FFC890"),
        ):
            lagune(x, y, rx, ry, c, 200)
        for x, y, e in ((24, 9, 1.0), (31, 6, 0.75), (18, 6, 0.7)):
            courbe((x - 2 * e, y), (x - e, y - 1.3 * e), (x, y), "#3A3A70", 0.5)
            courbe((x, y), (x + e, y - 1.3 * e), (x + 2 * e, y), "#3A3A70", 0.5)

        # 1.2 -- Skyline de West Bay -------------------------------------------
        skyline()

        # 1.3 -- La baie : or à l'horizon, bleu profond au premier plan --------
        eau = poly([(0, 52), (100, 52), (100, 100), (0, 100)])
        remplir(
            eau,
            degrade(52, 100, "#F6B878", "#D8909A", "#6A74A8", "#2A5A92", "#17406E"),
        )
        painter.save()
        painter.setClipPath(eau, Qt.ClipOperation.IntersectClip)
        painter.translate(0, 52)
        painter.scale(1, -0.6)
        painter.translate(0, -52)
        painter.setOpacity(0.32)
        skyline()
        painter.restore()
        painter.save()
        painter.setClipPath(eau, Qt.ClipOperation.IntersectClip)
        y, pas = 52.6, 0.7
        while y < 100:
            for _ in range(6):
                x = hasard.uniform(-8, 100)
                trait(
                    (x, y),
                    (x + hasard.uniform(3, 12), y),
                    QColor(20, 40, 100, 90),
                    0.22 + (y - 52) * 0.006,
                )
            for _ in range(4):
                x = hasard.uniform(0, 100)
                trait(
                    (x, y + 0.3),
                    (x + hasard.uniform(1.5, 5), y + 0.3),
                    QColor(255, 210, 140, 150),
                    0.22,
                )
            y += pas
            pas *= 1.07
        # Chemin de lumière du soleil
        for k in range(22):
            yy = 53.5 + k * 2.1
            w = 1.2 + k * 0.55
            xx = 46 + hasard.uniform(-1.8, 1.8)
            trait(
                (xx - w, yy),
                (xx + w, yy),
                QColor(255, 236, 170, max(70, 230 - k * 9)),
                0.3 + k * 0.02,
            )
        painter.restore()

        # 1.4 -- Boutre à l'horizon, puis le musée sur son îlot et son reflet --
        boutre_lointain(52, 57.2, 0.2)
        painter.save()
        painter.setClipPath(eau, Qt.ClipOperation.IntersectClip)
        painter.translate(0, 71)
        painter.scale(1, -0.45)
        painter.translate(0, -71)
        painter.setOpacity(0.3)
        musee()
        painter.restore()
        musee()

        # 1.5 -- Boutre au premier plan et son pavillon ------------------------
        boutre(62, 87, 0.9)
        base_x = 62 + 25.4 * 0.9
        drapeau(base_x + 0.6, 87 - 23 * 0.9, 12.5, 4.9)

        # 1.6 -- Mouettes dans la lumière --------------------------------------
        for x, y, e in ((78, 28, 1.0), (86, 23, 0.8), (70, 22, 0.7)):
            courbe((x - 2 * e, y), (x - e, y - 1.3 * e), (x, y), "#3A3A70", 0.5)
            courbe((x, y), (x + e, y - 1.3 * e), (x + 2 * e, y), "#3A3A70", 0.5)

    finally:
        painter.restore()
