################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.190 – Roumanie                                                           #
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


def draw_romania_icon(painter: QPainter, centre: QPointF, taille: float):
    """Château de Bran (« Dracula ») sous la pleine lune, dans les Carpates."""

    hasard = random.Random(4190)  # dessin identique à chaque affichage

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

    # ------------------------------------------------------------ éléments
    def chauve_souris(x, y, s, angle):
        """Silhouette de chauve-souris, ailes déployées."""
        painter.save()
        painter.translate(x, y)
        painter.rotate(angle)
        painter.scale(s, s)
        aile = forme(
            (0.4, -0.6),
            (2.6, -3.2, 5.8, -2.4),
            (4.6, -0.8),
            (4.0, 0.9),
            (3.0, -0.1),
            (2.2, 1.4),
            (1.3, 0.1),
            (0.5, 1.0),
        )
        remplir(aile, "#100C1E")
        painter.scale(-1, 1)
        remplir(aile, "#100C1E")
        painter.scale(-1, 1)
        disque(0, 0.1, 0.75, 1.25, "#100C1E")
        remplir(poly([(-0.55, -0.9), (-0.3, -1.9), (0, -1.0)]), "#100C1E")
        remplir(poly([(0, -1.0), (0.3, -1.9), (0.55, -0.9)]), "#100C1E")
        painter.restore()

    def tuiles(
        path,
        rang_y0,
        rang_y1,
        pas=1.15,
        clair="#D9633F",
        moyen="#B5452F",
        sombre="#6E2A2C",
        sens=1,
    ):
        """Toit de tuiles : dégradé, rangs et joints décalés."""
        zone = path.boundingRect()
        remplir(
            path,
            degrade_x(
                zone.left(),
                zone.right(),
                *((clair, moyen, sombre) if sens > 0 else (sombre, moyen, clair))
            ),
        )
        painter.save()
        painter.setClipPath(path, Qt.ClipOperation.IntersectClip)
        y = rang_y0
        rang = 0
        while y < rang_y1:
            trait(
                (zone.left() - 1, y),
                (zone.right() + 1, y),
                QColor(60, 14, 20, 105),
                0.2,
            )
            x = zone.left() + (0.6 if rang % 2 else 0)
            while x < zone.right():
                trait((x, y), (x, y + pas), QColor(60, 14, 20, 60), 0.14)
                x += 1.25
            y += pas
            rang += 1
        painter.restore()

    def fenetre(x, y, w, h, allumee=True, volets=False):
        """Petite baie cintrée, cadrée de pierre claire."""
        r = w / 2
        cadre = forme(
            (x - 0.45, y + h + 0.3),
            (x - 0.45, y + r),
            (x + r, y - 0.9),
            (x + w + 0.45, y + r),
            (x + w + 0.45, y + h + 0.3),
        )
        remplir(cadre, "#D9D1E2")
        verre = forme(
            (x, y + h), (x, y + r), (x + r, y - 0.35), (x + w, y + r), (x + w, y + h)
        )
        remplir(
            verre, degrade(y, y + h, "#FFE9A8", "#F2A444") if allumee else "#24213E"
        )
        if allumee:
            halo(x + r, y + h / 2, w * 2.0, "#FFC25A", 85)
            trait((x + r, y), (x + r, y + h), "#D9D1E2", 0.22)
        if volets:
            remplir(
                poly([(x - 0.9, y + 0.6), (x, y + 0.4), (x, y + h), (x - 0.9, y + h)]),
                "#5A3A2A",
            )
            remplir(
                poly(
                    [
                        (x + w, y + 0.4),
                        (x + w + 0.9, y + 0.6),
                        (x + w + 0.9, y + h),
                        (x + w, y + h),
                    ]
                ),
                "#4A2F24",
            )

    def mur(x0, x1, y0, y1, ombre_droite=0, texture=True):
        """Pan de mur crépi, éclairé par la lune à gauche."""
        zone = poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
        remplir(zone, degrade_x(x0, x1, "#EDE8F0", "#D6D0E2", "#A6A0C0"))
        if texture:
            painter.save()
            painter.setClipPath(zone, Qt.ClipOperation.IntersectClip)
            for _ in range(int((x1 - x0) * (y1 - y0) * 0.05)):
                x = hasard.uniform(x0, x1)
                y = hasard.uniform(y0, y1)
                trait(
                    (x, y),
                    (x + hasard.uniform(-0.4, 0.4), y + hasard.uniform(0.8, 2.4)),
                    QColor(90, 80, 110, 50),
                    0.18,
                )
            painter.restore()
        if ombre_droite:
            remplir(
                poly(
                    [
                        (x1 - (x1 - x0) * 0.22, y0),
                        (x1, y0),
                        (x1, y1),
                        (x1 - (x1 - x0) * 0.22, y1),
                    ]
                ),
                QColor(30, 24, 70, ombre_droite),
            )

    def chaines(x, y0, y1, cote):
        """Pierres d'angle (harpage) en saillie."""
        k = 0
        y = y0
        while y < y1:
            largeur = 1.2 if k % 2 == 0 else 0.8
            xx = x if cote < 0 else x - largeur
            painter.fillRect(QRectF(xx, y, largeur, 1.3), QColor("#BDB5CE"))
            y += 1.5
            k += 1

    def sapin(x, pied, h, couleur="#14283A", clair="#1E3B4A"):
        for k in range(4):
            bas = pied - h * (0.08 + 0.2 * k)
            demi = h * (0.30 - 0.055 * k)
            sommet = bas - h * 0.38
            remplir(poly([(x, sommet), (x + demi, bas), (x - demi, bas)]), couleur)
            remplir(poly([(x, sommet), (x, bas), (x - demi, bas)]), clair)

    def feuillu(x, y, r, couleurs):
        trait((x, y + r * 0.9), (x, y + r * 2.4), "#2E2230", r * 0.28)
        disque(x, y, r, r * 0.9, couleurs[0])
        disque(x - r * 0.35, y - r * 0.25, r * 0.62, r * 0.55, couleurs[1])
        disque(x + r * 0.45, y + r * 0.1, r * 0.45, r * 0.4, couleurs[2])

    def encadrer(x, y, l, h, motif):
        """Drapeau dans un cartouche arrondi, comme sur les autres pays."""
        painter.save()
        painter.translate(x, y)
        fond = QPainterPath()
        fond.addRoundedRect(QRectF(0, 0, l, h), 1.3, 1.3)
        painter.strokePath(fond, QPen(QColor("#FFF1D6"), 1.5))
        painter.setClipPath(fond, Qt.ClipOperation.IntersectClip)
        motif(l, h)
        painter.restore()

    def bandeau(x, y, l, h, couleur):
        painter.fillRect(QRectF(x, y, l, h), QColor(couleur))

    def roumanie(l, h):
        """Drapeau roumain."""
        for i, c in enumerate(("#002B7F", "#FCD116", "#CE1126")):
            bandeau(i * l / 3, 0, l / 3 + 0.05, h, c)

    painter.save()

    try:

        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        # 1.1 -- Ciel de crépuscule, étoiles et pleine lune --------------------
        painter.fillRect(
            QRectF(0, 0, 100, 100),
            degrade(0, 62, "#0C1236", "#262463", "#5B4585", "#C96A7C", "#F0A276"),
        )
        mx, my, mr = 32, 27, 11
        for _ in range(60):
            x, y = hasard.uniform(0, 100), hasard.uniform(0, 42)
            if (x - mx) ** 2 + (y - my) ** 2 < (mr + 8) ** 2:
                continue
            disque(x, y, 0.2, 0.2, QColor(255, 255, 255, int(220 - y * 3.2)))
        halo(mx, my, 30, "#FFD9A0", 150)
        halo(mx, my, 17, "#FFF0CC", 190)
        disque(mx, my, mr, mr, "#FFF3D0")
        painter.save()
        lune = QPainterPath()
        lune.addEllipse(QPointF(mx, my), mr, mr)
        painter.setClipPath(lune, Qt.ClipOperation.IntersectClip)
        painter.setBrush(
            degrade_x(
                mx - mr, mx + mr, QColor(255, 255, 240, 0), QColor(190, 160, 110, 60)
            )
        )
        painter.drawRect(QRectF(mx - mr, my - mr, 2 * mr, 2 * mr))
        for dx, dy, rx, ry in (
            (-4, -3, 3.4, 2.4),
            (3, -5, 2.4, 1.8),
            (2, 3.4, 3.8, 2.4),
            (-5, 4, 2.0, 1.5),
            (6, 0, 1.6, 2.2),
        ):
            disque(mx + dx, my + dy, rx, ry, QColor(206, 178, 126, 90))
        for dx, dy, r in ((-6, 1, 0.9), (4, -1, 0.7), (0, 6, 0.8), (-2, -7, 0.6)):
            disque(mx + dx, my + dy, r, r, QColor(220, 196, 150, 110))
        painter.restore()
        for x, y, w, a in (
            (8, 22, 24, 120),
            (24, 30, 26, 110),
            (46, 15, 22, 90),
            (70, 22, 24, 100),
        ):
            disque(x + w / 2, y, w / 2, 0.9, QColor(40, 30, 85, a))

        # 1.2 -- Carpates lointaines : crêtes, neige lunaire et brume ----------
        remplir(
            poly(
                [
                    (0, 54),
                    (8, 44),
                    (14, 48),
                    (24, 36),
                    (32, 46),
                    (40, 40),
                    (50, 49),
                    (60, 38),
                    (68, 46),
                    (78, 34),
                    (88, 44),
                    (100, 38),
                    (100, 70),
                    (0, 70),
                ]
            ),
            degrade(34, 70, "#4B4580", "#3A3470"),
        )
        for pts in (
            ((24, 36), (27, 41), (24.5, 40.2), (22.6, 42), (21, 40.4)),
            ((60, 38), (63.4, 43), (61, 42), (59, 44.4), (57, 42)),
            ((78, 34), (81.6, 40), (79.4, 38.8), (77, 41.4), (74.4, 39.4)),
            ((100, 38), (96, 43), (98.2, 43.4), (100, 45)),
        ):
            remplir(poly(list(pts)), QColor(214, 210, 238, 170))
        remplir(
            poly(
                [
                    (0, 62),
                    (12, 54),
                    (22, 60),
                    (34, 52),
                    (46, 61),
                    (58, 54),
                    (70, 60),
                    (82, 52),
                    (100, 58),
                    (100, 76),
                    (0, 76),
                ]
            ),
            degrade(52, 76, "#312C62", "#241F52"),
        )
        brume = QLinearGradient(0, 56, 0, 76)
        brume.setColorAt(0, QColor(200, 150, 200, 0))
        brume.setColorAt(1, QColor(170, 130, 200, 150))
        painter.fillRect(QRectF(0, 56, 100, 20), brume)

        # 1.3 -- Sapinière de la vallée, derrière le piton ---------------------
        for x in range(-2, 104, 4):
            sapin(
                x + hasard.uniform(-1, 1),
                78 + hasard.uniform(-1.5, 1.5),
                hasard.uniform(9, 14),
                "#18253F",
                "#223A55",
            )

        # 1.4 -- Piton rocheux sous le château : falaises verticales et facettes
        rocher = forme(
            (14, 100),
            (17, 86),
            (21, 74),
            (22, 66),
            (33, 64.6),
            (36.5, 57),
            (44, 53.4),
            (88, 52.8),
            (93, 56.5),
            (91.4, 62),
            (94, 68),
            (90.6, 75),
            (93.4, 84),
            (97, 100),
        )
        remplir(rocher, degrade_x(14, 96, "#9A93AC", "#716A8A", "#463F66", "#322E4E"))
        painter.save()
        painter.setClipPath(rocher, Qt.ClipOperation.IntersectClip)
        # Facettes de roche : plans éclairés à gauche, plans sombres à droite
        for pts, a in (
            (((36, 57), (44, 54), (50, 64), (44, 76), (38, 70)), 55),
            (((52, 54), (62, 54), (64, 68), (56, 80), (51, 70)), 35),
            (((68, 54), (80, 54), (78, 70), (72, 78), (66, 66)), 28),
            (((82, 55), (91, 57), (89, 74), (84, 82), (80, 66)), -50),
            (((22, 66), (33, 65), (30, 80), (22, 88), (19, 78)), 50),
        ):
            remplir(
                poly(list(pts)),
                QColor(255, 245, 255, a) if a > 0 else QColor(10, 6, 30, -a),
            )
        # Strates verticales du calcaire et fissures
        for _ in range(26):
            x = hasard.uniform(24, 92)
            y0 = hasard.uniform(55, 70)
            long = hasard.uniform(6, 20)
            courbe(
                (x, y0),
                (x + hasard.uniform(-1.5, 1.5), y0 + long / 2),
                (x + hasard.uniform(-1.5, 1.5), y0 + long),
                QColor(16, 12, 36, 120),
                hasard.uniform(0.25, 0.6),
            )
            courbe(
                (x + 0.5, y0),
                (x + 0.5, y0 + long / 2),
                (x + 0.5, y0 + long * 0.7),
                QColor(235, 225, 250, 45),
                0.25,
            )
        for yc in (62, 70):
            trait((24, yc), (92, yc + 1), QColor(230, 220, 245, 40), 0.3)
        painter.restore()
        # Arbustes et petits arbres accrochés aux corniches
        for x, y in (
            (38, 58.6),
            (46, 55),
            (86, 55.2),
            (91, 59),
            (92.6, 69),
            (24, 68),
            (22, 76),
            (92.4, 80),
        ):
            feuillu(x, y, 1.8, ("#9A4A24", "#D2772C", "#6A3A28"))
        for x, y, h in ((91, 62, 6), (94, 74, 5), (20, 80, 6), (24, 72, 5)):
            sapin(x, y, h, "#14283A", "#1E3B4A")

        # 1.5 -- Soubassement de pierre sous le château ------------------------
        remplir(
            poly([(36.4, 57), (44, 52.8), (91, 52.6), (93, 56), (36.4, 58.4)]),
            degrade_x(36, 93, "#A19AB4", "#726B8C", "#4A4468"),
        )
        for x in range(40, 92, 5):
            trait((x, 53.4), (x - 0.5, 57.4), QColor(25, 20, 50, 110), 0.3)

        # 1.6 -- Château de Bran : volumes, du fond vers l'avant ---------------
        base = 53.2

        # Petite tourelle cachée derrière l'aile de droite
        mur(88.8, 93.2, 28, base)
        remplir(poly([(87.6, 28), (91, 17), (94.4, 28)]), "#7E2C2A")
        tuiles(poly([(87.6, 28), (91, 17), (94.4, 28)]), 18, 28, sens=-1)

        # Aile de droite : toit bas, façade à galeries de bois
        mur(80, 96, 38, base + 0.6, ombre_droite=55)
        tuiles(
            poly([(78.6, 38.6), (97, 38.6), (92.6, 29.6), (83.2, 29.6)]),
            30,
            39,
            pas=1.1,
            sens=-1,
        )
        trait((78.6, 38.8), (97, 38.8), "#3A1E1E", 0.5)
        for niveau, y in enumerate((44.5, 50.4)):
            remplir(poly([(80, y), (96, y), (96, y + 0.9), (80, y + 0.9)]), "#6B452E")
            x = 80.5
            while x < 96:
                trait((x, y), (x, y - 3.6), "#5A3926", 0.3)
                x += 0.95
            trait((80, y - 3.6), (96, y - 3.6), "#7C5439", 0.5)
            for px in (80.5, 86.5, 92.5, 95.6):
                trait((px, y + 0.9), (px, y - 4.6), "#4A2E1E", 0.7)
        for x in (83, 89):
            fenetre(x, 40.6, 2, 3.2, allumee=True)
        fenetre(85.5, 46.4, 2, 3.4, allumee=False)
        fenetre(91.5, 46.4, 2, 3.4, allumee=True)

        # Bloc principal : grand pignon aux tuiles rouges
        mur(55, 73, 28, base, ombre_droite=0)
        remplir(
            poly([(73, base), (79, base - 2), (79, 26.6), (73, 28.6)]),
            degrade_x(73, 79, "#B2ACC8", "#6F6A94"),
        )
        chaines(55, 29, base, -1)
        chaines(73, 29, base, 1)
        # Toit : pignon avant et versant de droite dans l'ombre
        tuiles(poly([(53.2, 29), (63.8, 8.4), (74.6, 29)]), 9, 29, sens=1)
        tuiles(
            poly([(63.8, 8.4), (70, 7), (80.4, 27.6), (74.6, 29)]),
            8,
            29,
            clair="#8E3A32",
            moyen="#6E2A2C",
            sombre="#4A1C28",
            sens=1,
        )
        trait((53.2, 29), (63.8, 8.4), "#E58A5E", 0.5)
        trait((63.8, 8.4), (74.6, 29), "#7A2E2C", 0.5)
        trait((63.8, 8.4), (70, 7), "#8E3A32", 0.5)
        # Cheminées
        for cx, cy in ((59.6, 14.6), (67.2, 10.2)):
            remplir(
                poly([(cx, cy + 5.4), (cx, cy), (cx + 1.8, cy), (cx + 1.8, cy + 5.4)]),
                "#C9C1D8",
            )
            remplir(
                poly(
                    [
                        (cx - 0.4, cy),
                        (cx + 2.2, cy),
                        (cx + 1.8, cy - 0.8),
                        (cx - 0.0, cy - 0.8),
                    ]
                ),
                "#4E4668",
            )
        # Lucarne et fenêtres
        fenetre(62.3, 19.6, 3, 4.4, allumee=False)
        for x in (57.4, 68.4):
            fenetre(x, 31.2, 2.6, 4.8, allumee=True)
        # Fenêtre du vampire : silhouette à cape et yeux rouges
        fenetre(61.6, 31.0, 4.4, 7.6, allumee=True)
        halo(63.8, 34.8, 6, "#FF2A3A", 55)
        cape = forme(
            (63.8, 33.6),
            (62.2, 34.2),
            (61.7, 38.6),
            (65.9, 38.6),
            (65.4, 34.2),
            (63.8, 33.6),
        )
        remplir(cape, "#120C1C")
        remplir(
            poly(
                [
                    (62.4, 34.4),
                    (63.8, 33.4),
                    (65.2, 34.4),
                    (64.6, 35.4),
                    (63.8, 34.9),
                    (63.0, 35.4),
                ]
            ),
            "#120C1C",
        )
        disque(63.8, 33.3, 0.75, 0.9, "#120C1C")
        disque(63.45, 33.35, 0.17, 0.17, "#FF3A44")
        disque(64.15, 33.35, 0.17, 0.17, "#FF3A44")
        for x in (57.4, 68.4):
            fenetre(x, 39.6, 2.6, 4.6, allumee=(x < 60))
        for x in (56.4, 60.8, 65.2, 69.4):
            fenetre(x, 46.4, 2.2, 3.4, allumee=hasard.random() > 0.5)
        # Oriel d'angle en bois
        remplir(poly([(53.6, 42.5), (55, 41), (55, 46.4), (53.6, 47.5)]), "#6B452E")

        # Grande tourelle de droite, au toit conique très pointu
        for k in range(1):
            cx, r = 77.4, 3.6
            remplir(
                poly([(cx - r, base), (cx - r, 21), (cx + r, 21), (cx + r, base)]),
                degrade_x(cx - r, cx + r, "#EDE8F0", "#CBC5DC", "#8D87AE"),
            )
            for x in (cx - 1.8, cx + 0.6):
                fenetre(x, 25.4, 1.8, 3.6, allumee=True)
            fenetre(cx - 0.9, 34, 1.8, 3.2, allumee=False)
            tuiles(
                poly([(cx - r - 1.2, 21.4), (cx, 3.2), (cx + r + 1.2, 21.4)]),
                4,
                21.4,
                pas=1.05,
                sens=-1,
            )
            remplir(
                poly(
                    [
                        (cx - r - 1.2, 21.4),
                        (cx + r + 1.2, 21.4),
                        (cx + r + 0.6, 22.5),
                        (cx - r - 0.6, 22.5),
                    ]
                ),
                "#5A2A2A",
            )
            trait((cx, 3.2), (cx, 0.4), "#1C1830", 0.35)

        # Tour ronde de gauche et sa flèche
        cx, r = 49.6, 4.9
        remplir(
            forme((cx - r, base), (cx - r, 30.5), (cx + r, 30.5), (cx + r, base)),
            degrade_x(cx - r, cx + r, "#F1ECF3", "#D4CEE2", "#9D97BE"),
        )
        for y in (36.4, 42.4, 47.8):
            trait((cx - r, y), (cx + r, y), QColor(110, 100, 140, 70), 0.2)
        fenetre(cx - 3.2, 33.4, 2, 3.4, allumee=True)
        fenetre(cx + 0.4, 39.4, 2, 3.4, allumee=False)
        fenetre(cx - 2.4, 45.6, 2, 3.2, allumee=True)
        trait((cx - r + 0.4, 31), (cx - r + 0.4, base), QColor(255, 255, 255, 120), 0.5)
        tuiles(
            poly([(cx - r - 1.5, 31), (cx, 12.8), (cx + r + 1.5, 31)]),
            13.5,
            31,
            pas=1.1,
            sens=1,
        )
        remplir(
            poly(
                [
                    (cx - r - 1.5, 31),
                    (cx + r + 1.5, 31),
                    (cx + r + 0.9, 32.3),
                    (cx - r - 0.9, 32.3),
                ]
            ),
            "#5A2A2A",
        )
        trait((cx, 12.8), (cx, 9.6), "#1C1830", 0.35)
        remplir(poly([(cx, 9.6), (cx + 2.8, 10.4), (cx, 11.4)]), "#8E2A36")

        # Tour carrée de gauche, toit en pyramide
        mur(38.4, 45.2, 36, base + 0.4, ombre_droite=40)
        chaines(38.4, 37, base, -1)
        fenetre(40.4, 39.6, 2, 3.4, allumee=True)
        fenetre(40.4, 46, 2, 3.2, allumee=False)
        tuiles(poly([(37, 36.4), (41.8, 24.6), (46.6, 36.4)]), 25, 37, sens=1)
        trait((41.8, 24.6), (41.8, 22), "#1C1830", 0.35)

        # Porte fortifiée et mur d'enceinte qui descend vers le chemin
        remplir(
            poly([(33, 64), (38.4, 56.2), (38.4, 47), (33, 53)]),
            degrade_x(33, 38.4, "#8E88A8", "#5F5980"),
        )
        trait((33, 53), (38.4, 47), "#B5452F", 1.0)
        for k in range(1, 5):
            trait(
                (33 + k * 1.1, 64 - k * 1.5),
                (33 + k * 1.1, 53 - k * 1.2),
                QColor(25, 20, 50, 80),
                0.25,
            )
        mur(22.6, 33.4, 48.6, 64.6, ombre_droite=50)
        chaines(22.6, 49, 64.4, -1)
        tuiles(poly([(21.2, 48.8), (28, 38.4), (34.8, 48.8)]), 39, 49, pas=1.0, sens=1)
        trait((28, 38.4), (28, 36), "#1C1830", 0.35)
        remplir(
            forme((25.2, 64.6), (25.2, 58.8), (27.8, 56.4), (30.4, 58.8), (30.4, 64.6)),
            "#1B1630",
        )
        remplir(
            forme((25.8, 64.6), (25.8, 59.4), (27.8, 57.2), (29.8, 59.4), (29.8, 64.6)),
            degrade(57, 64, "#6A3A1E", "#2A1A12"),
        )
        for k in range(5):
            trait(
                (26.4 + k * 0.8, 58),
                (26.4 + k * 0.8, 64.4),
                QColor(10, 6, 16, 160),
                0.2,
            )
        fenetre(24.2, 52.4, 1.8, 3.2, allumee=True)
        fenetre(30, 52.4, 1.8, 3.2, allumee=True)
        # Lanterne à l'entrée
        trait((32.4, 60), (32.4, 56.4), "#2A2236", 0.4)
        halo(32.4, 59.4, 5, "#FFC25A", 200)
        disque(32.4, 59.4, 0.6, 0.7, "#FFE9A8")

        # 1.7 -- Brume qui monte de la vallée devant le piton ------------------
        voile = QLinearGradient(0, 66, 0, 82)
        voile.setColorAt(0, QColor(150, 120, 190, 0))
        voile.setColorAt(1, QColor(160, 130, 200, 170))
        painter.fillRect(QRectF(0, 66, 100, 16), voile)

        # 1.8 -- Forêt d'automne et sentier de pierre --------------------------
        remplir(
            poly([(0, 100), (0, 82), (100, 80), (100, 100)]),
            degrade(80, 100, "#2A2144", "#161230"),
        )
        for x in range(-2, 104, 3):
            y = 79 + hasard.uniform(-1.5, 3)
            sapin(x, y + 4, hasard.uniform(10, 15), "#122238", "#1B364A")
        for x, y, r in (
            (8, 80, 4.4),
            (20, 84, 3.8),
            (66, 82, 4.2),
            (80, 80, 4.6),
            (92, 83, 4.0),
            (48, 85, 3.4),
            (58, 84, 3.0),
        ):
            feuillu(
                x,
                y,
                r,
                hasard.choice(
                    (
                        ("#8F3C22", "#D67A2E", "#5A2C34"),
                        ("#A8541E", "#E9A23A", "#6A3624"),
                        ("#7A2E2A", "#C7512C", "#4A2A38"),
                    )
                ),
            )
        # Sentier : de plus en plus étroit vers la porte
        sentier = forme(
            (10, 100),
            (22, 88, 25, 80),
            (26, 73, 25.4, 66.4),
            (30.4, 66.4),
            (31, 74, 34, 82),
            (40, 92, 44, 100),
        )
        remplir(sentier, degrade(66, 100, "#B7A8B8", "#8A7A96", "#615272"))
        painter.save()
        painter.setClipPath(sentier, Qt.ClipOperation.IntersectClip)
        y, pas = 67, 1.1
        while y < 100:
            trait((0, y), (60, y), QColor(60, 48, 82, 90), 0.2 + (y - 66) * 0.01)
            y += pas
            pas *= 1.15
        painter.restore()

        # 1.9 -- Premier plan : grands arbres qui encadrent la scène -----------
        for x, y0, ep in ((2, 100, 5.0), (97, 100, 4.4)):
            remplir(
                forme(
                    (x - ep / 2, y0),
                    (x - ep * 0.35, 80, x - ep * 0.25, 58),
                    (x + ep * 0.25, 58),
                    (x + ep * 0.35, 80, x + ep / 2, y0),
                ),
                "#17101E",
            )
        for x, y, r in (
            (4, 56, 8.6),
            (11, 66, 7.0),
            (0, 70, 6.4),
            (96, 60, 8.4),
            (89, 70, 7.0),
            (100, 74, 6.0),
        ):
            cols = hasard.choice(
                (("#8F3C22", "#D67A2E", "#5A2C34"), ("#A8541E", "#E9A23A", "#6A3624"))
            )
            disque(x, y, r, r * 0.85, cols[0])
            disque(x - r * 0.3, y - r * 0.25, r * 0.65, r * 0.55, cols[1])
            disque(x + r * 0.4, y + r * 0.2, r * 0.5, r * 0.45, cols[2])
        for _ in range(26):
            x, y = hasard.uniform(0, 100), hasard.uniform(88, 100)
            disque(x, y, 0.7, 0.35, hasard.choice(("#C75A28", "#E9A23A", "#8F3C22")))

        # 1.10 -- Chauves-souris : sur la lune et près des tours ---------------
        for x, y, s, a in (
            (25, 25, 1.25, -10),
            (35, 30, 0.9, 14),
            (17, 34, 0.75, -18),
            (44, 7, 0.9, 8),
            (72, 4.4, 0.75, 22),
            (87, 17, 0.85, -8),
            (93, 31, 0.65, 12),
        ):
            chauve_souris(x, y, s, a)

        # 1.11 -- Drapeau ------------------------------------------------------
        encadrer(3, 3, 19.5, 13, roumanie)
    finally:
        painter.restore()
