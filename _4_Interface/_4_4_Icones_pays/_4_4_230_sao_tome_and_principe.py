################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.230 – São Tomé-et-Príncipe                                               #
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


def draw_sao_tome_and_principe_icon(painter: QPainter, centre: QPointF, taille: float):
    """Pico Cão Grande dans la forêt, roça et cacaoyer au premier plan (100 x 100)."""

    hasard = random.Random(4230)  # dessin identique à chaque affichage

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
        """Nappe de brume ou nuage : halo aplati."""
        painter.save()
        painter.translate(x, y)
        painter.scale(1, ry / rx)
        halo(0, 0, rx, couleur, alpha)
        painter.restore()

    def drapeau(x0, y0, l, h):
        """Drapeau vert, jaune, vert, à triangle rouge et deux étoiles noires (1:2)."""

        def pt(u, v):
            return (
                x0 + u * l / 24,
                y0 + v * h / 12 + 0.6 * (u / 24) * math.sin(u * 0.5),
            )

        def rect(u0, u1, v0, v1, couleur):
            haut = [pt(u0 + (u1 - u0) * k / 8, v0) for k in range(9)]
            bas = [pt(u1 - (u1 - u0) * k / 8, v1) for k in range(9)]
            remplir(poly(haut + bas), couleur)

        def etoile(u, v, r):
            points = []
            for k in range(10):
                ang = -math.pi / 2 + k * math.pi / 5
                rayon = r if k % 2 == 0 else r * 0.42
                points.append(pt(u + rayon * math.cos(ang), v + rayon * math.sin(ang)))
            remplir(poly(points), "#111111")

        rect(0, 24, 0, 3, "#12AD2B")
        rect(0, 24, 3, 9, "#FFCE00")
        rect(0, 24, 9, 12, "#12AD2B")
        triangle = [pt(0, 0)] + [pt(8.5 * k / 6, 6 * k / 6) for k in range(1, 6)]
        triangle += [pt(8.5, 6)] + [
            pt(8.5 * (6 - k) / 6, 12 - 6 * (6 - k) / 6) for k in range(1, 6)
        ]
        triangle += [pt(0, 12)]
        remplir(poly(triangle), "#D21034")
        etoile(14.0, 6, 2.1)
        etoile(19.6, 6, 2.1)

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
            (200, 14, "#3C8A3E"),
            (-20, 14, "#3C8A3E"),
            (235, 12, "#4FA04A"),
            (-55, 12, "#4FA04A"),
            (180, 10, "#2F7A38"),
            (10, 10, "#2F7A38"),
            (270, 9, "#5BAF54"),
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
        disque(x1 - 0.4, y1 + 1, 1.0, 1.0, "#7A5A32")

    def feuille(x, y, longueur, largeur, angle, clair, sombre, nervure=True):
        """Grande feuille tombante (bananier, cacaoyer) : base en (x, y)."""
        a = math.radians(angle)
        dx, dy = math.cos(a), -math.sin(a)
        nx, ny = -dy, dx
        bout = (x + longueur * dx, y + longueur * dy + longueur * 0.25)
        milieu = (x + longueur * 0.5 * dx, y + longueur * 0.5 * dy - longueur * 0.08)
        c1 = (milieu[0] + nx * largeur, milieu[1] + ny * largeur)
        c2 = (milieu[0] - nx * largeur, milieu[1] - ny * largeur)
        remplir(
            forme((x, y), (c1[0], c1[1], bout[0], bout[1]), (c2[0], c2[1], x, y)),
            degrade_x(min(x, bout[0]) - 1, max(x, bout[0]) + 1, clair, sombre),
        )
        if nervure:
            courbe(
                (x, y), (milieu[0], milieu[1]), bout, QColor(220, 240, 170, 130), 0.3
            )
            for k in range(1, 6):
                t = k / 6
                px = (1 - t) * x + t * bout[0]
                py = (1 - t) * y + t * bout[1] - longueur * 0.08 * math.sin(t * math.pi)
                trait(
                    (px, py),
                    (
                        px + nx * largeur * 0.7 * (1 - t),
                        py + ny * largeur * 0.7 * (1 - t) + 0.6,
                    ),
                    QColor(20, 70, 30, 70),
                    0.2,
                )
                trait(
                    (px, py),
                    (
                        px - nx * largeur * 0.7 * (1 - t),
                        py - ny * largeur * 0.7 * (1 - t) + 0.6,
                    ),
                    QColor(20, 70, 30, 70),
                    0.2,
                )

    def cabosse(x, y, s, angle, couleur):
        """Cabosse de cacao qui pend le long du tronc."""
        painter.save()
        painter.translate(x, y)
        painter.rotate(angle)
        painter.scale(s, s)
        remplir(
            forme(
                (0, -3),
                (1.9, -2.2, 2.0, 0),
                (1.6, 2.4, 0, 3.8),
                (-1.6, 2.4, -2.0, 0),
                (-1.9, -2.2, 0, -3),
            ),
            degrade_x(
                -2,
                2,
                QColor(couleur).lighter(125).name(),
                couleur,
                QColor(couleur).darker(135).name(),
            ),
        )
        for dx in (-1.0, 0, 1.0):
            courbe(
                (dx * 0.8, -2.8),
                (dx * 1.6, 0),
                (dx * 0.6, 3.4),
                QColor(60, 30, 10, 90),
                0.2,
            )
        disque(-0.8, -1.2, 0.4, 0.9, QColor(255, 255, 220, 90))
        trait((0, -3), (0, -3.8), "#4A3A20", 0.5)
        painter.restore()

    def perroquet(x, y, s):
        """Papagaio-cinzento : perroquet gris à queue rouge, perché."""
        painter.save()
        painter.translate(x, y)
        painter.scale(s, s)
        remplir(
            poly([(-1.0, 5.4), (1.0, 5.4), (1.4, 12), (-1.4, 12)]),
            degrade_x(-1.4, 1.4, "#E0343C", "#A8141C"),
        )
        remplir(
            forme(
                (0, -6),
                (3.2, -5, 3.6, 0),
                (2.8, 5, 0, 6.6),
                (-2.8, 5, -3.2, 0),
                (-3.2, -5, 0, -6),
            ),
            degrade_x(-3.2, 3.6, "#B2B6BC", "#8A8E94", "#5E6268"),
        )
        remplir(forme((-2.6, -2), (-4.4, 2, -2.6, 6.2), (-0.6, 3, -2.6, -2)), "#5E6268")
        for k in range(3):
            courbe(
                (-2.8, 0 + k * 1.6),
                (-1.6, 1.0 + k * 1.6),
                (-0.6, 0.4 + k * 1.6),
                QColor(40, 44, 50, 120),
                0.25,
            )
        disque(0.3, -7.8, 2.8, 2.7, "#A4A8AE")
        disque(1.2, -7.4, 1.5, 1.6, "#EEEEEE")
        disque(1.4, -7.8, 0.55, 0.55, "#1A1A1E")
        disque(1.5, -7.9, 0.2, 0.2, "#FFFFFF")
        remplir(
            forme(
                (2.4, -8.4),
                (5.0, -8.6, 5.2, -6.4),
                (4.0, -5.6, 3.4, -6.8),
                (3.0, -7.4, 2.4, -8.4),
            ),
            "#1A1A1E",
        )
        trait((-1.0, 6.4), (-1.0, 7.6), "#6A6A70", 0.5)
        trait((1.0, 6.4), (1.0, 7.6), "#6A6A70", 0.5)
        painter.restore()

    def bastao(x, y, h):
        """Bâton de l'empereur (gingembre de porcelaine), fleur emblématique de l'île."""
        trait((x, y), (x, y - h), "#2F7A38", 0.8)
        for k in range(6):
            t = k / 5
            r = 2.4 - 1.5 * t
            yy = y - h - 1.2 - k * 0.8
            disque(x, yy, r, r * 0.6, QColor("#E02A4A" if k % 2 == 0 else "#F06A7A"))
        disque(x, y - h - 6.6, 0.5, 0.5, "#FFE8A0")

    def roca(x, y, l):
        """Roça : grande maison de plantation jaune pâle aux toits de tuiles rouges."""
        mur = degrade_x(x, x + l, "#FAE8A8", "#F0D486", "#CBB06A")
        remplir(poly([(x, y), (x, y - 9), (x + l, y - 9), (x + l, y)]), mur)
        painter.fillRect(QRectF(x - 0.4, y - 1.2, l + 0.8, 1.2), QColor("#B8A36A"))
        # Toit à quatre pans
        remplir(
            poly(
                [
                    (x - 1.4, y - 8.8),
                    (x + 3.4, y - 13.4),
                    (x + l - 3.4, y - 13.4),
                    (x + l + 1.4, y - 8.8),
                ]
            ),
            degrade(-14 + y, y - 8.8, "#D2603A", "#A8442A"),
        )
        for k in range(1, 5):
            yy = y - 13.4 + k * 0.95
            trait((x + 3.4 - k, yy), (x + l - 3.4 + k, yy), QColor(80, 20, 10, 90), 0.2)
        # Pavillon central à fronton
        cx = x + l / 2
        remplir(
            poly(
                [(cx - 4.6, y), (cx - 4.6, y - 12), (cx + 4.6, y - 12), (cx + 4.6, y)]
            ),
            degrade_x(cx - 4.6, cx + 4.6, "#FFF0BE", "#F2DA8E", "#CDB46E"),
        )
        remplir(
            poly([(cx - 5.6, y - 11.8), (cx, y - 16.8), (cx + 5.6, y - 11.8)]),
            degrade_x(cx - 5.6, cx + 5.6, "#D2603A", "#9E4028"),
        )
        disque(cx, y - 13.4, 0.9, 0.9, "#F6EEDC")
        remplir(
            forme(
                (cx - 1.4, y),
                (cx - 1.4, y - 5),
                (cx - 0.7, y - 6.4),
                (cx, y - 6.8),
                (cx + 0.7, y - 6.4),
                (cx + 1.4, y - 5),
                (cx + 1.4, y),
            ),
            "#4A2E22",
        )
        # Fenêtres à volets verts, véranda de bois
        fen = int((l - 10) / 4.4)
        for side in (-1, 1):
            for k in range(fen // 2 + 1):
                wx = cx + side * (7.2 + k * 4.2) - 0.8
                if x + 1 < wx < x + l - 2.6:
                    painter.fillRect(QRectF(wx, y - 6.8, 1.6, 2.8), QColor("#4A6178"))
                    painter.fillRect(
                        QRectF(wx - 0.9, y - 6.8, 0.8, 2.8), QColor("#3E7A48")
                    )
                    painter.fillRect(
                        QRectF(wx + 1.7, y - 6.8, 0.8, 2.8), QColor("#3E7A48")
                    )
        trait((x + 0.5, y - 3.4), (cx - 4.8, y - 3.4), "#8A5A32", 0.4)
        trait((cx + 4.8, y - 3.4), (x + l - 0.5, y - 3.4), "#8A5A32", 0.4)
        for k in range(int((l - 9) / 1.4)):
            px = x + 0.7 + k * 1.4
            if px < cx - 4.8:
                trait((px, y - 3.4), (px, y - 0.2), "#8A5A32", 0.2)
        for k in range(int((l - 9) / 1.4)):
            px = cx + 5.0 + k * 1.4
            if px < x + l - 0.6:
                trait((px, y - 3.4), (px, y - 0.2), "#8A5A32", 0.2)

    def foret(haut, amp, phase, c_haut, c_bas, palette, n, rmin, rmax, graine):
        """Colline couverte de forêt dense, houppiers éclairés par la gauche."""
        rr = random.Random(graine)

        def contour(x):
            return (
                haut
                + amp * math.sin(x * 0.09 + phase)
                + amp * 0.5 * math.sin(x * 0.23 + phase * 1.7)
            )

        points = [(x, contour(x)) for x in range(-2, 104, 2)]
        remplir(
            poly(points + [(102, 100), (-2, 100)]),
            degrade(haut - 4, haut + 24, c_haut, c_bas),
        )
        for _ in range(n):
            x = rr.uniform(-1, 101)
            y = contour(x) + rr.uniform(0.5, 13)
            r = rr.uniform(rmin, rmax)
            c = rr.choice(palette)
            disque(x, y, r * 1.2, r, c)
            disque(x - r * 0.3, y - r * 0.3, r * 0.7, r * 0.55, QColor(c).lighter(125))
        for x in range(0, 100, 3):
            if rr.random() < 0.6:
                r = rr.uniform(rmin * 0.8, rmax)
                c = rr.choice(palette)
                disque(x + rr.uniform(-1, 1), contour(x) + 0.2, r * 1.2, r * 0.9, c)

    painter.save()

    try:

        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        # 1.1 -- Ciel équatorial -----------------------------------------------
        painter.fillRect(
            QRectF(0, 0, 100, 100),
            degrade(0, 52, "#4C9AE0", "#8CCBEE", "#D6EEF0", "#F4F8EC"),
        )
        halo(10, 11, 20, "#FFF6D0", 170)
        disque(10, 11, 3.4, 3.4, "#FFFBEA")
        for x, y, w in ((26, 6, 20), (78, 8, 20), (86, 24, 14)):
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
                    QColor(255, 255, 255, 215),
                )

        # 1.2 -- L'océan Atlantique, à l'ouest de l'île ------------------------
        painter.fillRect(QRectF(0, 40, 34, 9), degrade(40, 49, "#3E8ED0", "#1F6FB0"))
        trait((0, 40.2), (34, 40.2), QColor(255, 255, 255, 120), 0.3)
        for _ in range(12):
            x, y = hasard.uniform(0, 32), hasard.uniform(42, 48)
            trait(
                (x, y), (x + hasard.uniform(2, 5), y), QColor(255, 255, 255, 120), 0.2
            )

        # 1.3 -- Crêtes lointaines dans la brume -------------------------------
        crete = [
            (22, 49),
            (28, 43),
            (36, 40),
            (44, 42),
            (60, 38),
            (72, 41),
            (80, 37),
            (90, 39),
            (100, 35),
            (100, 54),
            (22, 54),
        ]
        remplir(poly(crete), degrade(35, 54, "#8CB6AA", "#6A9A88"))

        # 1.4 -- Pico Cão Grande : aiguille de phonolite sortant de la forêt ---
        pic = poly(
            [
                (50.5, 52),
                (52, 42),
                (54, 33),
                (55.6, 24),
                (57, 15),
                (58.4, 9),
                (59.6, 6.6),
                (61, 6.0),
                (62.4, 7.8),
                (63.2, 12),
                (64.4, 20),
                (65.6, 29),
                (67.2, 38),
                (69, 46),
                (71, 52),
            ]
        )
        remplir(pic, degrade_x(50.5, 71, "#A29E98", "#76726E", "#484650"))
        painter.save()
        painter.setClipPath(pic, Qt.ClipOperation.IntersectClip)
        for _ in range(70):
            x = hasard.uniform(52, 70)
            y0 = hasard.uniform(6, 34)
            trait(
                (x, y0),
                (x + hasard.uniform(-0.5, 0.5), y0 + hasard.uniform(6, 22)),
                QColor(30, 28, 36, 90),
                hasard.uniform(0.25, 0.7),
            )
        for _ in range(26):
            x = hasard.uniform(52, 66)
            y0 = hasard.uniform(8, 36)
            trait(
                (x, y0),
                (x + hasard.uniform(-0.4, 0.4), y0 + hasard.uniform(3, 11)),
                QColor(255, 244, 224, 70),
                0.3,
            )
        for y in (14, 22, 30, 38):
            courbe(
                (50, y),
                (60, y + hasard.uniform(-1, 1.4)),
                (72, y),
                QColor(40, 36, 44, 60),
                0.25,
            )
        # Corniches couvertes de végétation, surtout sur le flanc éclairé
        for _ in range(26):
            y = hasard.uniform(18, 46)
            largeur_pic = 2.4 + (y - 6) * 0.34
            x = 59.6 - largeur_pic * hasard.uniform(0.2, 1.0) + hasard.uniform(0, 2.0)
            r = hasard.uniform(0.7, 1.6)
            disque(x, y, r * 1.2, r, hasard.choice(("#2F6A3A", "#3F8A44", "#58A050")))
        painter.restore()
        lagune(60, 44, 20, 3.4, "#FFFFFF", 190)
        lagune(60.4, 24, 9, 1.0, "#FFFFFF", 110)
        lagune(60, 9, 6, 1.0, "#FFFFFF", 150)

        # 1.5 -- Forêt tropicale : deux plans de collines ----------------------
        foret(
            47,
            2.4,
            0.6,
            "#3F7A56",
            "#2A5E44",
            ("#356A4C", "#4A8A5E", "#2A5A40"),
            130,
            1.0,
            1.9,
            301,
        )
        for x, y0, y1, s in ((8, 52, 40, 0.7), (96, 52, 40.6, 0.7)):
            palmier(x, y0, x + 0.6, y1, s)
        foret(
            53,
            2.6,
            2.4,
            "#3C8A48",
            "#2A6A38",
            ("#2F7A3E", "#4A9A50", "#256236", "#5BAA54"),
            120,
            1.3,
            2.4,
            302,
        )

        # 1.6 -- Clairière de la roça : cacaoyers et séchoir à fèves -----------
        clairiere = forme(
            (-2, 62), (22, 57, 50, 60), (78, 58, 102, 62), (102, 82), (-2, 82)
        )
        remplir(clairiere, degrade(56, 82, "#B8D060", "#8DB048"))
        for _ in range(60):
            x, y = hasard.uniform(0, 100), hasard.uniform(62, 80)
            trait(
                (x, y),
                (x + hasard.uniform(-0.4, 0.4), y - hasard.uniform(0.6, 1.4)),
                hasard.choice(("#C8E070", "#5E8A30", "#9AC050")),
                0.25,
            )
        roca(11, 69, 38)
        trait((30, 52.2), (30, 40.4), "#6A5A4A", 0.5)
        disque(30, 40.2, 0.6, 0.6, "#D9B25A")
        drapeau(30.6, 41.0, 15, 7.5)
        # Séchoir : plate-forme de bois couverte de fèves
        sechoir = poly([(15, 71.4), (45, 71.4), (47.4, 77), (12.6, 77)])
        remplir(sechoir, degrade(71, 77, "#8A5A38", "#6A3E24"))
        painter.save()
        painter.setClipPath(sechoir, Qt.ClipOperation.IntersectClip)
        for k in range(6):
            yy = 72 + k * 0.95
            trait((10, yy), (50, yy), QColor(40, 20, 10, 90), 0.4)
        for _ in range(120):
            disque(
                hasard.uniform(13, 47),
                hasard.uniform(71.6, 77),
                hasard.uniform(0.25, 0.5),
                hasard.uniform(0.15, 0.3),
                hasard.choice(("#5A3420", "#3E2214", "#7A4A2C")),
            )
        painter.restore()
        painter.fillRect(QRectF(12.6, 77, 34.8, 0.7), QColor("#4A2E1C"))
        # Arbres d'ombrage et palmiers à huile aux abords
        palmier(4, 68, 4.8, 48, 0.9)
        palmier(96, 70, 95.4, 50, 0.9)

        # 1.7 -- Premier plan : sous-bois, bananiers, cacaoyer et perroquet ----
        remplir(
            forme((-2, 84), (30, 80, 60, 84), (90, 80, 102, 84), (102, 102), (-2, 102)),
            degrade(80, 100, "#2E6A38", "#1B4A2A"),
        )
        for _ in range(50):
            x, y = hasard.uniform(0, 100), hasard.uniform(84, 100)
            trait(
                (x, y),
                (x + hasard.uniform(-1, 1), y - hasard.uniform(1.5, 3.5)),
                hasard.choice(("#3E8A44", "#1E5A2A", "#5BAA54")),
                0.4,
            )
        for x, y, l, w, a, c1, c2 in (
            (-2, 100, 30, 4.4, 62, "#5FB654", "#2E7A3A"),
            (2, 102, 30, 4.4, 40, "#4FA64A", "#256A32"),
            (8, 100, 24, 3.6, 78, "#66BE5A", "#2E7A3A"),
            (102, 102, 28, 4.2, 120, "#5FB654", "#2E7A3A"),
            (98, 100, 26, 4.0, 138, "#4FA64A", "#256A32"),
        ):
            feuille(x, y, l, w, a, c1, c2)
        for x, y, h in ((17, 96, 8), (24, 98.6, 6.4), (11, 99, 6)):
            bastao(x, y, h)

        # Cacaoyer, ses cabosses et le papagaio-cinzento
        remplir(
            forme((77.4, 100), (78.2, 86, 78.6, 70), (82.4, 70), (82.8, 86, 84.4, 100)),
            degrade_x(77.4, 84.4, "#7A5A40", "#4E3624"),
        )
        for k in range(5):
            y = 72 + k * 5.6
            trait((78, y), (83, y + 0.4), QColor(40, 24, 14, 90), 0.3)
        courbe(
            (81.6, 72),
            (
                86,
                66,
            ),
            (90.6, 66.6),
            "#4E3624",
            1.7,
        )
        courbe((79, 71), (73, 65), (69, 66), "#4E3624", 1.4)
        for x, y, s, a, c in (
            (77.4, 78, 0.9, 6, "#E8B730"),
            (83.6, 82, 1.0, -6, "#D4562A"),
            (77.0, 89, 1.0, 4, "#7DA83A"),
            (84.4, 92, 0.9, -4, "#E8B730"),
            (79.6, 96, 0.8, 0, "#D4562A"),
            (88.6, 70, 0.8, 0, "#E8B730"),
        ):
            cabosse(x, y, s, a, c)
        for x, y, l, w, a, c1, c2 in (
            (80, 66, 14, 3.0, 40, "#4A9A4C", "#1E5A2C"),
            (80, 66, 14, 3.0, 140, "#3E8A44", "#1E5A2C"),
            (88, 66, 12, 2.6, 20, "#58A850", "#2A6A34"),
            (72, 66, 12, 2.6, 160, "#58A850", "#2A6A34"),
            (80, 64, 12, 2.6, 90, "#6AB85C", "#2E7A3A"),
        ):
            feuille(x, y, l, w, a, c1, c2, nervure=False)
        perroquet(88.6, 59.4, 1.0)
        trait((87.4, 66.2), (89.8, 66.2), "#6A6A70", 0.4)

        # 1.8 -- Oiseaux au loin -----------------------------------------------
        for x, y, e in ((44, 16, 1.0), (50, 12, 0.75), (38, 12, 0.7)):
            courbe((x - 2 * e, y), (x - e, y - 1.3 * e), (x, y), "#3A4A52", 0.5)
            courbe((x, y), (x + e, y - 1.3 * e), (x + 2 * e, y), "#3A4A52", 0.5)

    finally:
        painter.restore()
