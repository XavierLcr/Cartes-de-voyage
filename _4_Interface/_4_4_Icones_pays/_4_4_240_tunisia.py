################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.240 – Tunisie                                                            #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math
import random

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QLinearGradient, QPainter, QPainterPath, QPen


# 1 -- Fonction de création du dessin ------------------------------------------


def draw_tunisia_icon(
    painter: QPainter,
    centre: QPointF,
    taille: float,
):
    """Ruelle blanche et bleue de Sidi Bou Saïd, vers la mer (zone 100 x 100)."""

    hasard = random.Random(4240)  # dessin identique à chaque affichage

    # Perspective à un point de fuite : l'horizon est à y = 45, au centre.
    # d = profondeur (0 = au bord du cadre), s = échelle = 1 / (1 + d).
    fuite = 45

    def pos(cote, d, v, lat=None):
        """Point d'un mur (cote = -1 gauche, +1 droite) à la profondeur d,
        à la hauteur relative v (0 = sol, 1 = sommet du mur type)."""
        s = 1 / (1 + d)
        x = 50 + cote * 50 * s
        bas = fuite + 47 * s
        haut = fuite - 44 * s
        return (x, bas + (haut - bas) * v)

    def sol(lat, d):
        """Point du sol : lat = -1 (pied du mur gauche) ... +1 (mur droit)."""
        s = 1 / (1 + d)
        return (50 + lat * 50 * s, fuite + 47 * s)

    def forme(depart, *segments):
        """Contour fermé : (x, y) = droite, (cx, cy, x, y) = courbe."""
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
        painter.fillPath(path, brosse)

    def trait(p1, p2, couleur, epaisseur):
        pen = QPen(QColor(couleur) if isinstance(couleur, str) else couleur, epaisseur)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        painter.drawLine(QPointF(*p1), QPointF(*p2))
        painter.setPen(Qt.PenStyle.NoPen)

    def disque(x, y, rx, ry, couleur):
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(couleur if isinstance(couleur, QColor) else QColor(couleur))
        painter.drawEllipse(QPointF(x, y), rx, ry)

    def bougainvillee(cx, cy, rx, ry, nombre, taille_fleur=1.0):
        """Masse de feuilles vertes et de bractées magenta."""
        for _ in range(nombre):
            x = cx + hasard.uniform(-rx, rx)
            y = cy + hasard.uniform(-ry, ry)
            r = taille_fleur * hasard.uniform(0.8, 1.5)
            disque(x, y, r * 1.2, r * 0.9, hasard.choice(("#3E7D3A", "#4F9143")))
        for _ in range(nombre * 2):
            x = cx + hasard.uniform(-rx, rx) * 0.95
            y = cy + hasard.uniform(-ry, ry) * 0.95
            r = taille_fleur * hasard.uniform(0.5, 1.0)
            disque(
                x,
                y,
                r,
                r * 0.85,
                hasard.choice(("#D6336C", "#E64980", "#C2255C", "#F06595")),
            )

    def contour_ouvert(cote, d0, d1, v0, hs, hauteur_arc, n=14):
        """Ouverture à arc : bas v0, départ de l'arc hs, flèche hauteur_arc."""
        dc, dw = (d0 + d1) / 2, d1 - d0
        points = [pos(cote, d0, v0), pos(cote, d0, hs)]
        for k in range(1, n):
            a = math.pi * (1 - k / n)
            points.append(
                pos(
                    cote,
                    dc + dw / 2 * -math.cos(a) * -1 * 1,
                    hs + hauteur_arc * math.sin(a),
                )
            )
        points += [pos(cote, d1, hs), pos(cote, d1, v0)]
        return points

    def porte(cote, d0, d1, hs, arc):
        """Porte bleue cloutée, à arc, avec son encadrement de pierre."""
        marge = (d1 - d0) * 0.09
        remplir(
            poly(
                contour_ouvert(cote, d0 - marge, d1 + marge, 0, hs + 0.02, arc + 0.03)
            ),
            "#D7E3F1",
        )
        cadre = poly(contour_ouvert(cote, d0, d1, 0, hs, arc))
        remplir(
            cadre,
            degrade_y(
                pos(cote, d0, 0)[1], pos(cote, d0, hs + arc)[1], "#1B5CA8", "#2F7BC9"
            ),
        )
        painter.save()
        painter.setClipPath(cadre, Qt.ClipOperation.IntersectClip)
        s = 1 / (1 + (d0 + d1) / 2)
        dm = (d0 + d1) / 2
        trait(pos(cote, dm, 0), pos(cote, dm, hs + arc), "#0F3F78", 0.5 * s + 0.2)
        for i in range(4):
            for j in range(6):
                d = d0 + (i + 0.5) / 4 * (d1 - d0)
                if abs(d - dm) < 0.02:
                    continue
                v = (j + 0.6) / 6.0 * hs * 0.98
                x, y = pos(cote, d, v)
                disque(x, y, 0.55 * s + 0.15, 0.55 * s + 0.15, "#A9CDF2")
        x, y = pos(cote, dm + (d1 - d0) * 0.12, hs * 0.42)
        disque(x, y, 0.9 * s + 0.2, 0.9 * s + 0.2, "#E8C25A")
        painter.restore()
        painter.setPen(QPen(QColor("#0F3F78"), 0.3))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(cadre)
        painter.setPen(Qt.PenStyle.NoPen)
        # Marche de pierre
        remplir(
            poly(
                [
                    pos(cote, d0 - marge, 0),
                    pos(cote, d1 + marge, 0),
                    sol(cote * (1 - 0.05 / (1 + d0)), d1 + marge),
                    sol(cote * (1 - 0.05 / (1 + d0)), d0 - marge),
                ]
            ),
            "#CFC8B8",
        )

    def fenetre(cote, d0, d1, v0, v1, treillis=True):
        """Fenêtre à moucharabieh bleu (ou grille de fer forgé)."""
        marge = (d1 - d0) * 0.07
        cadre_ext = poly(
            [
                pos(cote, d0 - marge, v0 - 0.025),
                pos(cote, d0 - marge, v1 + 0.025),
                pos(cote, d1 + marge, v1 + 0.025),
                pos(cote, d1 + marge, v0 - 0.025),
            ]
        )
        remplir(cadre_ext, "#2A6DB5")
        vit = poly(
            [pos(cote, d0, v0), pos(cote, d0, v1), pos(cote, d1, v1), pos(cote, d1, v0)]
        )
        remplir(vit, "#1A2F4A")
        painter.save()
        painter.setClipPath(vit, Qt.ClipOperation.IntersectClip)
        s = 1 / (1 + (d0 + d1) / 2)
        n = 5
        for i in range(n + 1):
            d = d0 + (d1 - d0) * i / n
            if treillis:
                trait(
                    pos(cote, d, v0),
                    pos(cote, d + (d1 - d0) / n * 0, v1),
                    "#5AA0E8",
                    0.35 * s + 0.12,
                )
        for j in range(5):
            v = v0 + (v1 - v0) * j / 4
            trait(pos(cote, d0, v), pos(cote, d1, v), "#5AA0E8", 0.35 * s + 0.12)
        if treillis:
            for i in range(n):
                da, db = d0 + (d1 - d0) * i / n, d0 + (d1 - d0) * (i + 1) / n
                trait(pos(cote, da, v0), pos(cote, db, v1), "#3F86D0", 0.25 * s + 0.1)
                trait(pos(cote, da, v1), pos(cote, db, v0), "#3F86D0", 0.25 * s + 0.1)
        painter.restore()
        # Appui de fenêtre avec pot de fleurs
        remplir(
            poly(
                [
                    pos(cote, d0 - marge * 1.4, v0 - 0.025),
                    pos(cote, d1 + marge * 1.4, v0 - 0.025),
                    pos(cote, d1 + marge * 1.4, v0 - 0.05),
                    pos(cote, d0 - marge * 1.4, v0 - 0.05),
                ]
            ),
            "#E9E5DA",
        )

    def mur(cote, d0, d1, h, ombre=0):
        """Façade blanche d'un bâtiment ; ombre = voile sombre (sous l'arche)."""
        points = [
            pos(cote, d0, 0),
            pos(cote, d0, h),
            pos(cote, d1, h),
            pos(cote, d1, 0),
        ]
        x0, x1 = points[0][0], points[3][0]
        if cote < 0:
            couleurs = ("#FFFFFF", "#F6F4EE", "#E4E3DF")
        else:
            couleurs = ("#A9BCD6", "#C6D3E4", "#D9E3EE")
        remplir(poly(points), degrade_x(x0, x1, *couleurs))
        # Corniche
        remplir(
            poly(
                [
                    pos(cote, d0, h - 0.04),
                    pos(cote, d0, h),
                    pos(cote, d1, h),
                    pos(cote, d1, h - 0.04),
                ]
            ),
            QColor(255, 255, 255, 120) if cote < 0 else QColor(120, 145, 180, 70),
        )
        # Plinthe bleue
        remplir(
            poly(
                [
                    pos(cote, d0, 0),
                    pos(cote, d0, 0.035),
                    pos(cote, d1, 0.035),
                    pos(cote, d1, 0),
                ]
            ),
            "#2C6FB8" if cote < 0 else "#2A5C98",
        )
        if ombre:
            remplir(poly(points), QColor(40, 60, 100, ombre))

    def face_avant(cote, d, h_haut, h_bas_d):
        """Face d'un bâtiment plus haut, tournée vers nous, au-dessus du voisin."""
        s = 1 / (1 + d)
        x_mur = 50 + cote * 50 * s
        y_haut = fuite - 44 * s * h_haut
        y_bas = fuite + 47 * s
        x_ext = 0 if cote < 0 else 100
        rect = poly([(x_ext, y_haut), (x_mur, y_haut), (x_mur, y_bas), (x_ext, y_bas)])
        remplir(
            rect,
            (
                degrade_x(x_ext, x_mur, "#FFFFFF", "#F8F6F0")
                if cote < 0
                else degrade_x(x_mur, x_ext, "#EFEAE0", "#DDD6C8")
            ),
        )

    def ouverture(s, flechit=18):
        """Ouverture en arc d'un passage couvert, à l'échelle s."""
        xl, xr = 50 - 50 * s, 50 + 50 * s
        yb = fuite + 47 * s
        ysp = fuite - 12 * s
        r = flechit * s
        path = QPainterPath(QPointF(xl, yb))
        path.lineTo(xl, ysp)
        path.arcTo(QRectF(xl, ysp - r, xr - xl, 2 * r), 180, -180)
        path.lineTo(xr, yb)
        path.closeSubpath()
        return path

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

    def releve(couleur, contours, k):
        """Contours relevés sur le drapeau officiel, pour une hauteur de 100."""
        p = QPainterPath()
        p.setFillRule(Qt.FillRule.WindingFill)
        for contour in contours.split(" / "):
            points = [[float(v) * k for v in xy.split(",")] for xy in contour.split()]
            p.moveTo(*points[0])
            for point in points[1:]:
                p.lineTo(*point)
            p.closeSubpath()
        painter.fillPath(p, QColor(couleur))

    def tunisie(l, h):
        """Croissant et étoile rouges dans un disque blanc."""
        embleme = (
            "73.6,31.3 78.5,31.6 82.7,32.9 87,35.6 89.9,38.7 85.6,36 80.7,34.9 "
            "75.7,35.5 71.2,37.7 67.5,41.5 65.4,46.2 65,51.6 66.3,56.2 68.1,59.3 "
            "70.3,61.5 72.8,63.2 76,64.5 79.2,65 82,64.9 86.5,63.6 89.9,61.2 "
            "88.9,62.5 85.9,65.1 81.4,67.5 76.9,68.6 72.1,68.5 67.6,67.2 63.5,64.8 "
            "60.4,61.7 57.9,57.6 56.6,53.9 56.2,49.5 56.8,45.3 58.8,40.5 61.1,37.4 "
            "65.3,33.9 69.5,32 / 76.5,39.4 81.3,45.9 89,43.4 84.2,49.9 89,56.5 "
            "81.3,54 76.5,60.6 76.5,52.5 68.8,50 76.5,47.5 / 75.2,25 99.9,25 "
            "99.9,48.7 99.4,44.2 97.7,39.5 95.2,35.2 92.1,31.8 88.8,29.1 84.6,26.8 "
            "80,25.4 / 50,25 74.7,25 70.2,25.4 65.3,26.8 61.2,29.1 57.7,31.8 "
            "54.7,35.2 52.2,39.5 50.6,44.2 50,48.7 / 99.9,51.2 99.9,74.9 76.7,74.9 "
            "80.8,74.3 85.2,72.8 89.7,70.2 93,67.4 95.6,64.1 97.9,59.9 99.5,55.2 / "
            "50,51.1 50.4,55.2 51.8,59.5 53.7,63.3 56.6,67.1 60.2,70.2 64.7,72.8 "
            "69.1,74.3 73.1,74.9 50,74.9"
        )
        bandeau(0, 0, l, h, "#E70013")
        disque_blanc = QPainterPath()
        disque_blanc.addEllipse(QPointF(l / 2, h / 2), h / 4, h / 4)
        painter.fillPath(disque_blanc, QColor("#FFFFFF"))
        releve("#E70013", embleme, h / 100)

    painter.save()

    try:

        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        # 1.1 -- Ciel, mer et village lointain ---------------------------------
        painter.fillRect(
            QRectF(0, 0, 100, fuite),
            degrade_y(0, fuite, "#4FA3E0", "#A8D6F0", "#EAF4F4"),
        )
        painter.fillRect(
            QRectF(0, fuite, 100, 55), degrade_y(fuite, 62, "#2E8FD6", "#1766B0")
        )
        for x, y, w in ((30, 47.5, 12), (62, 49, 9), (46, 52, 7), (70, 46.5, 5)):
            trait((x, y), (x + w, y), QColor(255, 255, 255, 90), 0.3)
        # Voilier
        remplir(poly([(58, 44.6), (58, 40), (61.4, 44.6)]), "#FFFFFF")
        remplir(poly([(57.4, 44.8), (62, 44.8), (60.8, 45.6), (58.4, 45.6)]), "#E8E1D0")
        # Cap au loin
        remplir(forme((8, fuite), (22, 41.5, 34, fuite)), "#9FB8CC")
        # Maisons lointaines et minaret carré à toit vert
        for x, y, w, h in (
            (38.5, 41, 4.5, 5),
            (43.5, 42.5, 4, 3.5),
            (47.5, 40.8, 3.5, 5.2),
        ):
            painter.fillRect(QRectF(x, y, w, h), QColor("#FAF8F2"))
            painter.fillRect(
                QRectF(x + w * 0.55, y + h * 0.4, w * 0.22, h * 0.34), QColor("#2F78C8")
            )
        painter.fillRect(QRectF(43, 27, 3.4, 16), QColor("#FFFFFF"))
        painter.fillRect(QRectF(45, 27, 1.4, 16), QColor("#E3E1DA"))
        remplir(poly([(42.6, 27), (44.7, 22.6), (46.8, 27)]), "#2E8B57")
        for y in (30.5, 35):
            painter.fillRect(QRectF(44, y, 1.1, 2.4), QColor("#2B4A6B"))
        # Cyprès et palmier
        remplir(
            forme((58.2, 46), (56.8, 40, 58.8, 34), (60.8, 40, 59.6, 46)), "#2E6A3C"
        )
        trait((64, 47), (64.4, 38), "#6B4A2C", 0.7)
        for ang in (-70, -35, 0, 35, 70):
            a = math.radians(ang - 90)
            trait(
                (64.4, 38),
                (64.4 + 4.6 * math.cos(a), 38 + 3.6 * math.sin(a) + 1.4),
                "#3E8E4A",
                0.8,
            )

        # 1.2 -- Sol de la ruelle : pavés, ombre de droite, marches ------------
        s_f = 1 / (1 + 3.55)
        rue = poly([sol(-1, -0.2), sol(1, -0.2), sol(1, 3.55), sol(-1, 3.55)])
        remplir(rue, degrade_y(fuite + 47 * s_f, 100, "#E2D9C6", "#CFC4AE"))
        painter.save()
        painter.setClipPath(rue, Qt.ClipOperation.IntersectClip)
        for k in range(-8, 9):
            trait((50, fuite), (50 + k * 14, 100), "#BFB49C", 0.25)
        d = 0.05
        while d < 4:
            s = 1 / (1 + d)
            trait((0, fuite + 47 * s), (100, fuite + 47 * s), "#BFB49C", 0.2)
            d *= 1.3
            d += 0.06
        # Ombre portée par le mur de droite
        remplir(
            poly([(53.6, 55), (62, 55), (100, 92), (100, 100), (68, 100)]),
            QColor(30, 70, 130, 70),
        )
        # Marches
        for dm in (0.55, 1.1, 2.25, 3.0):
            s = 1 / (1 + dm)
            ys = fuite + 47 * s
            remplir(
                poly([(0, ys - 2.4 * s), (100, ys - 2.4 * s), (100, ys), (0, ys)]),
                "#F4EFE4",
            )
            trait((0, ys), (100, ys), "#B9AE96", 0.35)
        painter.restore()

        # 1.3 -- Bâtiments lointains (après l'arche) ---------------------------
        face_avant(-1, 1.78, 0.95, 0)
        face_avant(1, 1.78, 0.85, 0)
        mur(-1, 2.7, 3.55, 0.72)
        mur(1, 2.9, 3.55, 0.98)
        face_avant(1, 2.9, 0.98, 0)
        mur(-1, 1.78, 2.7, 0.95)
        mur(1, 1.78, 2.9, 0.85)
        porte(-1, 2.05, 2.5, 0.34, 0.1)
        fenetre(1, 2.1, 2.7, 0.3, 0.55)
        fenetre(-1, 2.95, 3.35, 0.25, 0.48, treillis=False)
        bougainvillee(60, 36.5, 5, 3, 18, 0.75)
        bougainvillee(40.5, 37.5, 4, 2.5, 14, 0.7)

        # 1.4 -- Arche : voûte, murs intérieurs puis façade --------------------
        d_a0, d_a1 = 1.38, 1.78
        s_a0, s_a1 = 1 / (1 + d_a0), 1 / (1 + d_a1)
        mur(-1, d_a0, d_a1, 0.95, ombre=70)
        mur(1, d_a0, d_a1, 0.95, ombre=50)
        voute = ouverture(s_a0).subtracted(ouverture(s_a1))
        remplir(voute, degrade_y(30, 60, "#8FA3BC", "#C7D3E2"))
        haut_arche = fuite - 44 * s_a0 * 1.14
        facade = QPainterPath()
        facade.addRect(QRectF(0, haut_arche, 100, fuite + 47 * s_a0 - haut_arche))
        facade = facade.subtracted(ouverture(s_a0))
        remplir(facade, degrade_x(0, 100, "#FFFFFF", "#FBF9F4", "#E6E2D8"))
        # Moulure autour de l'arche
        painter.setPen(QPen(QColor("#CFC9BA"), 0.7))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(ouverture(s_a0))
        painter.setPen(Qt.PenStyle.NoPen)
        remplir(
            poly(
                [
                    (0, haut_arche),
                    (100, haut_arche),
                    (100, haut_arche + 1.2),
                    (0, haut_arche + 1.2),
                ]
            ),
            "#F0EDE4",
        )
        # Fenêtre de l'étage au-dessus de l'arche et bougainvillée
        painter.fillRect(QRectF(46.5, 16.6, 7, 4.2), QColor("#2A6DB5"))
        painter.fillRect(QRectF(47.4, 17.4, 5.2, 3), QColor("#1A2F4A"))
        for x in (48.7, 50, 51.3):
            trait((x, 17.4), (x, 20.4), "#5AA0E8", 0.3)
        bougainvillee(36, haut_arche + 3, 8, 3.2, 26, 0.9)
        bougainvillee(65, haut_arche + 3, 9, 3.2, 28, 0.9)

        # 1.5 -- Bâtiments proches ---------------------------------------------
        mur(-1, 0.95, d_a0, 0.8)
        fenetre(-1, 1.08, 1.28, 0.34, 0.6, treillis=False)
        mur(1, -0.2, d_a0, 0.9)
        # Porte et fenêtre côté droit
        fenetre(1, 0.12, 0.78, 0.38, 0.72)
        porte(1, 0.98, 1.24, 0.42, 0.1)
        mur(-1, -0.2, 0.95, 1.05)
        porte(-1, 0.2, 0.66, 0.5, 0.13)
        fenetre(-1, 0.3, 0.56, 0.74, 0.94)
        fenetre(-1, 0.78, 0.9, 0.46, 0.66, treillis=False)

        # Bougainvillée sur les toits et sur le mur de gauche
        bougainvillee(14, 8, 15, 4, 40, 1.1)
        bougainvillee(24, 29, 5, 3.5, 20, 0.85)
        bougainvillee(88, 18, 12, 6, 44, 1.1)
        bougainvillee(75, 33, 6, 3, 22, 0.85)

        # 1.6 -- Premier plan : pots de fleurs et chat endormi -----------------
        def pot(lat, d, couleur_fleur):
            x, y = sol(lat, d)
            s = 1 / (1 + d)
            w, h = 7 * s, 8 * s
            remplir(
                poly(
                    [
                        (x - w / 2, y - h),
                        (x + w / 2, y - h),
                        (x + w * 0.35, y),
                        (x - w * 0.35, y),
                    ]
                ),
                degrade_x(x - w / 2, x + w / 2, "#D9825A", "#B25A3A"),
            )
            disque(x, y - h, w * 0.55, w * 0.18, "#8C4529")
            for _ in range(int(14 * s * 2.2)):
                disque(
                    x + hasard.uniform(-w * 0.7, w * 0.7),
                    y - h - hasard.uniform(0, h * 1.25),
                    w * 0.2,
                    w * 0.17,
                    hasard.choice(("#3E7D3A", "#4F9143", couleur_fleur)),
                )

        pot(-0.84, 0.55, "#FFFFFF")
        pot(-0.9, 0.18, "#E64980")
        pot(0.8, 0.35, "#F8D34C")

        # Chat tigré endormi sur le pavé
        cx, cy = 71, 83
        disque(cx + 1, cy + 3.8, 9, 1.3, QColor(40, 60, 100, 70))
        trait((cx - 5.4, cy + 1.2), (cx - 8.4, cy - 1.6), "#C47A2C", 1.5)
        corps = forme(
            (cx - 6, cy + 3),
            (cx - 7, cy - 3, cx, cy - 3.6),
            (cx + 6, cy - 3, cx + 6, cy + 3),
        )
        remplir(corps, degrade_y(cy - 4, cy + 3, "#E8A04A", "#C47A2C"))
        for dx in (-3.5, -1, 1.5):
            trait((cx + dx, cy - 3), (cx + dx + 0.8, cy - 0.4), "#9A5A1C", 0.5)
        disque(cx + 5.5, cy + 0.6, 2.8, 2.5, "#E8A04A")
        remplir(
            poly([(cx + 3.7, cy - 1), (cx + 4.2, cy - 3.6), (cx + 5.6, cy - 1.7)]),
            "#C47A2C",
        )
        remplir(
            poly([(cx + 6, cy - 1.8), (cx + 7.4, cy - 3.4), (cx + 7.9, cy - 0.6)]),
            "#C47A2C",
        )
        painter.setPen(QPen(QColor("#4A2E14"), 0.35))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        for ex in (4.8, 6.6):
            p = QPainterPath(QPointF(cx + ex - 0.7, cy + 0.5))
            p.quadTo(cx + ex, cy + 1.2, cx + ex + 0.7, cy + 0.5)
            painter.drawPath(p)
        painter.setPen(Qt.PenStyle.NoPen)
        disque(cx + 8, cy + 1.6, 0.4, 0.3, "#E58B93")

        # 1.7 -- Drapeau -------------------------------------------------------
        encadrer(33, 3, 18, 12, tunisie)
    finally:
        painter.restore()
