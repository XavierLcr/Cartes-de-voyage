################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.256 – Vietnam                                                            #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------

import math
import random

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QBrush,
    QColor,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QRadialGradient,
    QTransform,
)

# 1 -- Fonction de création du dessin ------------------------------------------


def draw_vietnam_icon(
    painter: QPainter,
    centre: QPointF,
    taille: float,
    avec_drapeau: bool = True,
):
    """
    Dessine le Vietnam dans une zone locale de 100 x 100.

    Pics karstiques de la baie d'Halong, jonque, rizières en terrasses,
    pagode au Pilier unique, sampan et rameuse au nón lá, buffle d'eau et
    son jeune flûtiste, lotus, bambous, lanternes de Hội An, aigrettes et
    drapeau (optionnel).
    La densité des détails suit la taille demandée.
    """

    detail = taille >= 96  # détails moyens
    fin = taille >= 220  # détails très fins

    # 1.1 -- Outils ------------------------------------------------------------

    def poly(*points):
        path = QPainterPath(QPointF(*points[0]))
        for p in points[1:]:
            path.lineTo(*p)
        path.closeSubpath()
        return path

    def rect(x, y, l, h, r=0):
        path = QPainterPath()
        path.addRoundedRect(QRectF(x, y, l, h), r, r)
        return path

    def courbe(depart, *segments, ferme=True):
        path = QPainterPath(QPointF(*depart))
        for s in segments:
            path.cubicTo(*s)
        if ferme:
            path.closeSubpath()
        return path

    def arc(x1, y1, cx, cy, x2, y2):
        path = QPainterPath(QPointF(x1, y1))
        path.quadTo(QPointF(cx, cy), QPointF(x2, y2))
        return path

    def rgba(c, a=255):
        q = QColor(c)
        q.setAlpha(a)
        return q

    def degrade(y1, y2, *couleurs):
        g = QLinearGradient(0, y1, 0, y2)
        for i, c in enumerate(couleurs):
            g.setColorAt(i / (len(couleurs) - 1), QColor(c))
        return g

    def remplir(path, couleur):
        if isinstance(couleur, str):
            couleur = QColor(couleur)
        painter.fillPath(path, QBrush(couleur))

    def trait(path, couleur, epaisseur):
        pen = QPen(QColor(couleur), epaisseur)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        painter.strokePath(path, pen)

    def ligne(x1, y1, x2, y2, couleur, epaisseur):
        path = QPainterPath(QPointF(x1, y1))
        path.lineTo(x2, y2)
        trait(path, couleur, epaisseur)

    def ovale(x, y, rx, ry, couleur, angle=0):
        path = QPainterPath()
        path.addEllipse(QPointF(0, 0), rx, ry)
        t = QTransform()
        t.translate(x, y)
        t.rotate(angle)
        remplir(t.map(path), couleur)

    def disque(x, y, r, couleur):
        ovale(x, y, r, r, couleur)

    def etoile(x, y, r, couleur):
        pts = []
        for i in range(10):
            a = math.radians(-90 + i * 36)
            rr = r if i % 2 == 0 else r * 0.382
            pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
        remplir(poly(*pts), couleur)

    # 1.2 -- Ciel d'aube -------------------------------------------------------

    def ciel():
        remplir(
            rect(0, 0, 100, 60),
            degrade(0, 55, "#2F6F9E", "#6FB0C4", "#BFDCCF", "#FFE0B0", "#FFC09A"),
        )
        halo = QRadialGradient(QPointF(55, 30), 27)
        halo.setColorAt(0, rgba("#FFF3C0", 230))
        halo.setColorAt(1, rgba("#FFD090", 0))
        disque(55, 30, 27, halo)
        disque(55, 30, 6.0, degrade(24, 36, "#FFFCEB", "#FFD27A"))
        for x, y, l, h in (
            (42, 9, 24, 1.3),
            (63, 22, 20, 1.1),
            (30, 27, 22, 1.0),
            (88, 34, 26, 1.2),
            (8, 33, 18, 0.9),
        ):
            ovale(x, y + h * 0.5, l * 0.45, h * 0.8, rgba("#FFC9A0", 140))
            ovale(x, y, l * 0.5, h, rgba("#FFF6EA", 190))
            ovale(x + l * 0.1, y - h * 0.7, l * 0.25, h * 0.9, rgba("#FFF6EA", 190))

    # 1.3 -- Baie d'Halong -----------------------------------------------------

    def karst(x, base, larg, haut, graine, roche, ombre, vert, clair):
        """Piton calcaire aux parois raides, coiffé de végétation."""
        alea = random.Random(graine)
        gauche = [(x - larg / 2, base)]
        for fx, fy in ((0.46, 0.28), (0.36, 0.55), (0.38, 0.72), (0.24, 0.90)):
            gauche.append(
                (
                    x - larg * fx + alea.uniform(-0.8, 0.8),
                    base - haut * fy + alea.uniform(-0.8, 0.8),
                )
            )
        sommet = [(x - larg * 0.07, base - haut), (x + larg * 0.08, base - haut * 0.95)]
        droite = []
        for fx, fy in ((0.22, 0.84), (0.34, 0.66), (0.33, 0.42), (0.47, 0.22)):
            droite.append(
                (
                    x + larg * fx + alea.uniform(-0.8, 0.8),
                    base - haut * fy + alea.uniform(-0.8, 0.8),
                )
            )
        forme = poly(*gauche, *sommet, *droite, (x + larg / 2, base))
        remplir(forme, degrade(base - haut, base, roche, ombre))
        painter.save()
        painter.setClipPath(forme, Qt.ClipOperation.IntersectClip)
        remplir(
            poly(
                (x + larg * 0.05, base - haut - 1),
                (x + larg, base - haut),
                (x + larg, base),
                (x + larg * 0.18, base),
                (x + larg * 0.02, base - haut * 0.5),
            ),
            rgba("#1C3548", 70),
        )
        if detail:
            for _ in range(int(larg * haut / (7 if fin else 20))):
                xx = x + alea.uniform(-0.5, 0.5) * larg
                yy = base - alea.uniform(0, 1) * haut
                ligne(
                    xx,
                    yy,
                    xx + alea.uniform(-0.4, 0.4),
                    yy + alea.uniform(1, 3.5),
                    rgba(alea.choice(("#F4E3C8", "#1C3548", "#8C7A66")), 80),
                    0.22,
                )
        # Manteau de végétation : sommet et corniches
        bouquets = [
            (x, base - haut * 0.96, larg * 0.28, 70),
            (x - larg * 0.3, base - haut * 0.68, larg * 0.16, 30),
            (x + larg * 0.28, base - haut * 0.55, larg * 0.17, 30),
            (x - larg * 0.36, base - haut * 0.2, larg * 0.2, 36),
            (x + larg * 0.36, base - haut * 0.12, larg * 0.2, 36),
        ]
        for bx, by, r, n in bouquets:
            ovale(bx, by, r, r * 0.55, vert)
            for _ in range(n if fin else n // 3):
                dx, dy = alea.uniform(-1.15, 1.15), alea.uniform(-0.9, 1.1)
                disque(
                    bx + dx * r,
                    by + dy * r * 0.65,
                    alea.uniform(0.3, 0.75),
                    clair if dy < -0.1 else vert,
                )
        painter.restore()

    def baie():
        for x, h, l, g in (
            (34, 17, 11, 1),
            (46, 11, 12, 2),
            (65, 15, 10, 3),
            (90, 19, 13, 4),
            (76, 10, 11, 5),
        ):
            karst(x, 55, l, h, g, "#A9BCC4", "#8FAAB4", "#7FA29A", "#9CBCAA")
        ovale(55, 54.5, 50, 1.6, rgba("#FFF0E0", 150))
        eau = rect(0, 54.5, 100, 46)
        remplir(eau, degrade(54.5, 100, "#C8DCC8", "#5FAFA4", "#2C857F", "#175A5C"))
        for x, base, l, h, g in (
            (71, 62, 16, 30, 11),
            (93, 61, 18, 37, 12),
            (31, 59, 11, 21, 13),
        ):
            # Reflet puis piton
            remplir(
                poly(
                    (x - l / 2, base),
                    (x + l / 2, base),
                    (x + l * 0.2, base + h * 0.4),
                    (x - l * 0.25, base + h * 0.35),
                ),
                rgba("#1E5A52", 90),
            )
            karst(x, base, l, h, g, "#B7AE98", "#5E6E66", "#2F6440", "#5E9A50")
            ligne(
                x - l / 2 - 1,
                base + 0.2,
                x + l / 2 + 1,
                base + 0.2,
                rgba("#FFFFFF", 160),
                0.35,
            )
        alea = random.Random(4)
        if detail:
            for _ in range(240 if fin else 80):
                x, y = alea.uniform(0, 100), alea.uniform(56, 100)
                l = 0.6 + (y - 55) * 0.07
                ligne(
                    x,
                    y,
                    x + l,
                    y,
                    rgba(
                        alea.choice(("#FFFFFF", "#FFE2B8", "#0E4A4E")),
                        alea.randint(60, 140),
                    ),
                    0.2,
                )
        # Sillon doré sous le soleil
        for i in range(12):
            y = 56 + i * 1.5
            l = 2 + i * 0.5 + alea.uniform(-1, 1)
            ligne(
                55 - l / 2 + alea.uniform(-1.5, 1.5),
                y,
                55 + l / 2,
                y,
                rgba("#FFEBB0", 170 - i * 10),
                0.35,
            )

    def jonque(x, y, e):
        """Jonque de la baie d'Halong à voiles lattées."""
        painter.save()
        painter.translate(x, y)
        painter.scale(e, e)
        ovale(0, 2.8, 11, 1.2, rgba("#0E3A3C", 110))

        def voile(mx, haut, larg, bas):
            forme = courbe(
                (mx - larg * 0.35, bas),
                (
                    mx - larg * 0.55,
                    bas - haut * 0.45,
                    mx - larg * 0.3,
                    bas - haut * 0.8,
                    mx + larg * 0.05,
                    bas - haut,
                ),
                (
                    mx + larg * 0.55,
                    bas - haut * 0.78,
                    mx + larg * 0.75,
                    bas - haut * 0.4,
                    mx + larg * 0.62,
                    bas - 0.6,
                ),
                (mx + larg * 0.3, bas - 0.1, mx, bas, mx - larg * 0.35, bas),
            )
            ligne(mx, bas + 1.5, mx, bas - haut - 1.2, "#4A2E1C", 0.4)
            remplir(forme, degrade(bas - haut, bas, "#E0793A", "#B04A24", "#8C3519"))
            painter.save()
            painter.setClipPath(forme, Qt.ClipOperation.IntersectClip)
            for i in range(1, 7):
                yy = bas - haut * i / 7
                trait(
                    arc(mx - larg, yy + 0.9, mx, yy - 0.5, mx + larg, yy + 0.6),
                    "#5E2410",
                    0.28,
                )
                trait(
                    arc(mx - larg, yy + 0.55, mx, yy - 0.85, mx + larg, yy + 0.25),
                    rgba("#FFC08A", 120),
                    0.18,
                )
            painter.restore()
            trait(forme, "#5E2410", 0.25)

        voile(-5.2, 10, 5.4, -0.8)
        voile(0.6, 15, 7.2, -1.0)
        voile(6.6, 8.5, 4.6, -0.8)
        coque = courbe(
            (-10.5, -2.6),
            (-7, -0.6, 4, -0.5, 8, -1.2),
            (9, -2.6, 10, -3.2, 11, -3.4),
            (10.2, 0, 8.6, 2.4, 6.5, 2.6),
            (2, 3.0, -4, 3.0, -7.5, 2.3),
            (-9, 1.2, -10.2, -0.8, -10.5, -2.6),
        )
        remplir(coque, degrade(-3, 3, "#8A5A34", "#4C2D18"))
        trait(coque, "#2E1A0C", 0.3)
        trait(arc(-9.6, -0.8, 0, 1.0, 10.2, -1.6), "#D9A25A", 0.35)
        for i in range(9):
            disque(-6 + i * 1.45, 1.3, 0.25, "#F2C879")
        painter.restore()

    # 1.4 -- Rizières en terrasses ---------------------------------------------

    def rizieres():
        colline = courbe(
            (0, 38),
            (7, 37, 10, 44, 17, 46),
            (25, 48, 28, 57, 36, 61),
            (43, 64, 46, 72, 48, 77),
            (34, 80, 12, 82, 0, 82),
        )
        remplir(colline, degrade(38, 80, "#4F8A3C", "#7DAE3E"))
        painter.save()
        painter.setClipPath(colline, Qt.ClipOperation.IntersectClip)
        teintes = ("#B9D94A", "#7FB436", "#D8D455", "#94C63E", "#A8D0B0", "#6AA233")
        y, i = 49.0, 0
        while y < 84:
            ep = 2.0 + i * 0.32
            bande = courbe(
                (-2, y - 3),
                (8, y - 7, 16, y + 3, 26, y + 0.5),
                (36, y - 2, 42, y + 5, 52, y + 4),
                (52, y + 4 + ep, 52, y + 4 + ep, 52, y + 4 + ep),
                (42, y + 5 + ep, 36, y - 2 + ep, 26, y + 0.5 + ep),
                (16, y + 3 + ep, 8, y - 7 + ep, -2, y - 3 + ep),
            )
            teinte = teintes[i % len(teintes)]
            remplir(bande, teinte)
            # Muret de terre et son ombre
            bord = courbe(
                (-2, y - 3),
                (8, y - 7, 16, y + 3, 26, y + 0.5),
                (36, y - 2, 42, y + 5, 52, y + 4),
                ferme=False,
            )
            trait(bord.translated(0, 0.45), "#3F6A24", 0.7)
            trait(bord, "#E4EFA0", 0.28)
            if detail:
                alea = random.Random(i + 80)
                for _ in range(90 if fin else 30):
                    t = alea.random()
                    p = bord.pointAtPercent(t)
                    yy = p.y() + alea.uniform(0.6, ep - 0.2)
                    ligne(
                        p.x(),
                        yy,
                        p.x() + alea.uniform(-0.3, 0.3),
                        yy - 0.8,
                        alea.choice(("#4F8420", "#E9F27A", "#6E9E2A")),
                        0.2,
                    )
            y += ep + 0.25
            i += 1
        painter.restore()
        for x, y, h in (
            (2, 44, 6),
            (6, 45, 5),
            (10.5, 47.5, 4.2),
            (20, 50.5, 3.6),
            (23, 52, 3),
        ):
            arbre(x, y, h)
        maison_pilotis(10, 59)

    def arbre(x, y, h):
        ligne(x, y + 1, x, y - h * 0.5, "#4A3322", h * 0.1)
        for dx, dy, r in ((-0.28, -0.55, 0.3), (0.28, -0.58, 0.32), (0, -0.85, 0.36)):
            disque(x + dx * h, y + dy * h, r * h, "#2C5E34")
            disque(x + (dx - 0.08) * h, y + (dy - 0.08) * h, r * h * 0.62, "#4C8A40")

    def maison_pilotis(x, y):
        for dx in (0.6, 3.0, 5.4, 7.8):
            ligne(x + dx, y - 2.2, x + dx, y + 0.4, "#4A3020", 0.45)
        remplir(rect(x, y - 5.6, 8.4, 3.6), "#A97442")
        for i in range(9):
            ligne(
                x + i * 1.0 + 0.2, y - 5.6, x + i * 1.0 + 0.2, y - 2.0, "#7A4E28", 0.18
            )
        remplir(rect(x + 3.3, y - 4.8, 1.6, 2.8), "#3A2414")
        toit = courbe(
            (x - 1.6, y - 4.9),
            (x + 0.4, y - 7.4, x + 1.2, y - 8.6, x + 2.0, y - 9.4),
            (x + 4, y - 9.1, x + 5, y - 9.1, x + 6.6, y - 9.4),
            (x + 7.4, y - 8.2, x + 8.6, y - 6.8, x + 10, y - 4.9),
            (x + 6, y - 5.4, x + 2, y - 5.4, x - 1.6, y - 4.9),
        )
        remplir(toit, degrade(y - 9.4, y - 5, "#C9A158", "#7E5A2C"))
        trait(toit, "#4A3218", 0.25)
        if detail:
            for i in range(14):
                xx = x - 0.8 + i * 0.75
                ligne(
                    x + 2.0 + (xx - x + 0.8) * 0.46,
                    y - 9.1,
                    xx,
                    y - 5.3,
                    rgba("#F4D592", 120),
                    0.14,
                )

    # 1.5 -- Pagode au Pilier unique -------------------------------------------

    def pagode(x, y):
        """Chùa Một Cột (Hanoï) ; (x, y) = niveau de l'eau sous le pilier."""
        # Bassin maçonné et reflets
        ovale(x, y + 1.2, 13, 2.2, rgba("#0E3A3C", 130))
        for i in range(8):
            yy = y + 1.5 + i * 1.3
            l = 3.6 - i * 0.2
            ligne(x - l / 2, yy, x + l / 2, yy, rgba("#D9CFC0", 130 - i * 13), 0.6)
        # Pilier de pierre
        pilier = rect(x - 2.4, y - 13, 4.8, 13.6, 0.6)
        g = QLinearGradient(x - 2.4, 0, x + 2.4, 0)
        g.setColorAt(0, QColor("#8E8A80"))
        g.setColorAt(0.35, QColor("#E4DFD2"))
        g.setColorAt(1, QColor("#6E6A62"))
        remplir(pilier, g)
        for yy in (y - 9, y - 5, y - 1.4):
            ligne(x - 2.4, yy, x + 2.4, yy, "#6E6A62", 0.25)
        ovale(x, y + 0.5, 3.4, 0.8, "#7C776C")
        # Consoles de bois rayonnantes
        for dx in (-9, -5.5, 5.5, 9):
            ligne(x + dx * 0.22, y - 8, x + dx, y - 13.6, "#5A2A16", 1.1)
            ligne(x + dx * 0.22, y - 8.4, x + dx, y - 14, "#A65A30", 0.3)
        # Plancher et garde-corps
        remplir(rect(x - 11, y - 14.8, 22, 1.7, 0.3), "#7A3A1E")
        ligne(x - 11, y - 14.6, x + 11, y - 14.6, "#D98C50", 0.35)
        # Corps du sanctuaire
        murs = rect(x - 8.6, y - 24, 17.2, 9.4)
        remplir(murs, degrade(y - 24, y - 14.6, "#8C2F1C", "#B5452A"))
        remplir(rect(x - 3.2, y - 22, 6.4, 7.4), "#2A100A")
        disque(x, y - 18.3, 1.5, "#F2B33D")
        disque(x, y - 17.8, 0.7, "#8C2F1C")
        for s in (-1, 1):
            # Fenêtres à claustra
            fx = x + s * 5.6
            remplir(rect(fx - 1.7, y - 21.6, 3.4, 5.0), "#F4C66A")
            for i in range(1, 4):
                ligne(
                    fx - 1.7 + i * 0.85,
                    y - 21.6,
                    fx - 1.7 + i * 0.85,
                    y - 16.6,
                    "#6A2414",
                    0.25,
                )
                ligne(
                    fx - 1.7,
                    y - 21.6 + i * 1.25,
                    fx + 1.7,
                    y - 21.6 + i * 1.25,
                    "#6A2414",
                    0.25,
                )
            trait(rect(fx - 1.7, y - 21.6, 3.4, 5.0), "#3E140A", 0.35)
        for dx in (-8.6, -3.4, 3.4, 8.6):
            ligne(x + dx, y - 24, x + dx, y - 14.8, "#5A1C0E", 0.9)
            ligne(x + dx - 0.2, y - 24, x + dx - 0.2, y - 14.8, "#E0784A", 0.22)
        for i in range(23):
            ligne(
                x - 10.6 + i * 0.96,
                y - 16.4,
                x - 10.6 + i * 0.96,
                y - 14.8,
                "#D9824A",
                0.3,
            )
        ligne(x - 10.8, y - 16.5, x + 10.8, y - 16.5, "#E8A060", 0.45)
        # Grand toit de tuiles aux angles relevés
        toit = QPainterPath(QPointF(x - 15.5, y - 26.8))
        toit.cubicTo(x - 12.5, y - 24.2, x - 10, y - 23.2, x - 7, y - 23.4)
        toit.cubicTo(x - 2, y - 23.8, x + 2, y - 23.8, x + 7, y - 23.4)
        toit.cubicTo(x + 10, y - 23.2, x + 12.5, y - 24.2, x + 15.5, y - 26.8)
        toit.cubicTo(x + 11, y - 27.2, x + 8, y - 30.5, x + 7, y - 33.6)
        toit.cubicTo(x + 2, y - 33, x - 2, y - 33, x - 7, y - 33.6)
        toit.cubicTo(x - 8, y - 30.5, x - 11, y - 27.2, x - 15.5, y - 26.8)
        toit.closeSubpath()
        remplir(toit, degrade(y - 34, y - 23, "#C4623A", "#8E3A22", "#6E2A18"))
        painter.save()
        painter.setClipPath(toit, Qt.ClipOperation.IntersectClip)
        for i in range(-13, 14):
            trait(
                arc(x + i * 0.62, y - 34, x + i * 0.85, y - 28, x + i * 1.22, y - 22),
                "#5A200F",
                0.3,
            )
        if detail:
            for yy in (y - 31.4, y - 29.2, y - 27.0, y - 25.0):
                xx = x - 15
                while xx < x + 15:
                    trait(
                        arc(xx, yy, xx + 0.55, yy + 0.8, xx + 1.1, yy),
                        rgba("#F0A070", 150),
                        0.18,
                    )
                    xx += 1.1
        painter.restore()
        trait(toit, "#4A180C", 0.35)
        # Arêtiers et pointes recourbées
        for s in (-1, 1):
            arete = courbe(
                (x + s * 7, y - 33.6),
                (x + s * 8, y - 30.5, x + s * 11, y - 27.2, x + s * 15.5, y - 26.8),
                ferme=False,
            )
            trait(arete, "#3E2A22", 0.9)
            trait(arete.translated(0, -0.3), "#C9B8A0", 0.22)
            trait(
                courbe(
                    (x + s * 14.6, y - 26.6),
                    (
                        x + s * 17,
                        y - 27,
                        x + s * 17.4,
                        y - 29.4,
                        x + s * 15.6,
                        y - 29.6,
                    ),
                    ferme=False,
                ),
                "#3E2A22",
                0.85,
            )
        # Faîtage : deux dragons encadrant la lune
        ligne(x - 7.4, y - 33.7, x + 7.4, y - 33.7, "#3E2A22", 1.3)
        for s in (-1, 1):
            dragon = courbe(
                (x + s * 1.9, y - 34.4),
                (x + s * 3, y - 37, x + s * 4.4, y - 33.8, x + s * 5.8, y - 35.4),
                (x + s * 6.8, y - 36.6, x + s * 8.4, y - 34.8, x + s * 7.8, y - 37.2),
                ferme=False,
            )
            trait(dragon, "#2E5A4A", 0.85)
            trait(dragon.translated(0, -0.22), "#8FC0A0", 0.22)
            disque(x + s * 1.9, y - 34.6, 0.7, "#2E5A4A")
            disque(x + s * 1.8, y - 34.8, 0.18, "#FFD24A")
        disque(x, y - 35.6, 1.5, "#F6B93A")
        disque(x - 0.4, y - 36.0, 0.7, "#FFE58A")

    # 1.6 -- Sampan et rameuse -------------------------------------------------

    def non_la(x, y, l):
        """Chapeau conique en feuilles de latanier."""
        forme = courbe(
            (x - l, y),
            (x - l * 0.5, y - l * 0.3, x - l * 0.15, y - l * 0.75, x, y - l * 0.82),
            (x + l * 0.15, y - l * 0.75, x + l * 0.5, y - l * 0.3, x + l, y),
            (x + l * 0.5, y + l * 0.26, x - l * 0.5, y + l * 0.26, x - l, y),
        )
        remplir(
            forme, degrade(y - l * 0.8, y + l * 0.2, "#FFF0BC", "#E3C06E", "#A8823C")
        )
        trait(forme, "#7A5A24", 0.18)
        if detail:
            for k in (-0.6, -0.2, 0.2, 0.6):
                trait(
                    arc(
                        x,
                        y - l * 0.8,
                        x + k * l * 0.5,
                        y - l * 0.35,
                        x + k * l,
                        y + l * 0.1,
                    ),
                    rgba("#8A6A2C", 150),
                    0.11,
                )

    def sampan(x, y):
        ovale(x, y + 3.4, 17, 1.8, rgba("#0E3A3C", 130))
        # Rameuse debout à l'arrière
        rx, ry = x - 10.5, y - 0.5
        for dx in (-0.8, 0.9):
            ligne(rx + dx, ry - 5, rx + dx * 1.3, ry + 0.8, "#1E1A24", 1.25)
        tunique = courbe(
            (rx - 1.7, ry - 4.2),
            (rx - 2.0, ry - 7, rx - 1.6, ry - 9.6, rx - 0.6, ry - 10.2),
            (rx + 0.6, ry - 10.6, rx + 1.8, ry - 9.6, rx + 2.0, ry - 8),
            (rx + 2.2, ry - 6, rx + 2.1, ry - 4.6, rx + 1.9, ry - 3.8),
            (rx + 0.6, ry - 3.4, rx - 0.6, ry - 3.6, rx - 1.7, ry - 4.2),
        )
        remplir(tunique, degrade(ry - 10, ry - 4, "#9A4FA8", "#6A2E7C"))
        disque(rx + 0.3, ry - 11.4, 1.35, "#EAB98C")
        trait(
            courbe(
                (rx - 0.8, ry - 11.4),
                (rx - 2.0, ry - 10, rx - 1.6, ry - 8, rx - 1.9, ry - 6.8),
                ferme=False,
            ),
            "#181014",
            0.8,
        )
        disque(rx + 0.8, ry - 11.4, 0.18, "#181014")
        non_la(rx + 0.3, ry - 12.0, 3.4)
        # Rame et bras
        ligne(rx + 4.6, ry - 8.6, rx - 5.8, ry + 4.4, "#6A4424", 0.55)
        ovale(rx - 6.2, ry + 4.9, 0.75, 2.0, "#8A5C32", 40)
        for dx, dy in ((3.2, -6.9), (4.4, -8.3)):
            trait(
                arc(rx + 0.7, ry - 9, rx + 1.8, ry + dy + 0.8, rx + dx, ry + dy),
                "#6A2E7C",
                0.85,
            )
            disque(rx + dx, ry + dy, 0.5, "#EAB98C")
        # Coque effilée en bois
        coque = courbe(
            (x - 16, y - 2.4),
            (x - 11, y + 0.4, x + 9, y + 0.6, x + 17, y - 3.4),
            (x + 14.5, y + 1.6, x + 11, y + 3.8, x + 7, y + 4.0),
            (x + 1, y + 4.4, x - 6, y + 4.3, x - 10, y + 3.5),
            (x - 13, y + 2.4, x - 15, y - 0.2, x - 16, y - 2.4),
        )
        # Chargement (marché flottant)
        for dx, couleurs in (
            (-3.6, ("#E8462E", "#F2762E", "#D92B3A")),
            (2.4, ("#F9D423", "#F2A91E", "#FFE45E")),
            (8.2, ("#E85A9B", "#FFFFFF", "#B55AC8")),
        ):
            alea = random.Random(int(dx * 10) + 70)
            for _ in range(24):
                disque(
                    x + dx + alea.uniform(-2.1, 2.1),
                    y - 1.4 - alea.uniform(0, 2.0),
                    alea.uniform(0.55, 0.9),
                    alea.choice(couleurs),
                )
            panier = poly(
                (x + dx - 2.9, y - 1.4),
                (x + dx + 2.9, y - 1.4),
                (x + dx + 2.2, y + 1.0),
                (x + dx - 2.2, y + 1.0),
            )
            remplir(panier, "#B98A46")
            for i in range(-2, 3):
                ligne(
                    x + dx + i * 1.05,
                    y - 1.4,
                    x + dx + i * 0.85,
                    y + 1.0,
                    "#7A5424",
                    0.2,
                )
            ligne(x + dx - 3.0, y - 1.4, x + dx + 3.0, y - 1.4, "#E3BC74", 0.45)
        remplir(coque, degrade(y - 2, y + 4, "#9C6636", "#6E4220", "#44260F"))
        trait(coque, "#2E1808", 0.3)
        bord = courbe(
            (x - 16, y - 2.4),
            (x - 11, y + 0.4, x + 9, y + 0.6, x + 17, y - 3.4),
            ferme=False,
        )
        trait(bord, "#D9A868", 0.55)
        trait(bord.translated(0, 2.0), "#3A2010", 0.22)
        for dy, l in ((4.6, 13), (5.7, 8)):
            trait(
                arc(x - l, y + dy, x, y + dy + 0.9, x + l, y + dy),
                rgba("#D9F2EC", 160),
                0.3,
            )

    # 1.7 -- Buffle d'eau et jeune flûtiste ------------------------------------

    def buffle(x, y, e):
        painter.save()
        painter.translate(x, y)
        painter.scale(e, e)
        ovale(0, 0.4, 16, 2.0, rgba("#0E3A3C", 130))
        peau, ombre, bord = "#5E5C66", "#44424C", "#26242C"

        def patte(px, couleur):
            forme = courbe(
                (px - 2.4, -8),
                (px - 1.6, -4, px - 1.4, -2, px - 1.7, 0.4),
                (px - 0.5, 0.8, px + 0.8, 0.8, px + 1.8, 0.4),
                (px + 1.4, -2, px + 1.8, -4, px + 2.6, -8),
            )
            remplir(forme, couleur)
            trait(forme, bord, 0.25)

        patte(-6.5, ombre)
        patte(5.0, ombre)
        trait(
            courbe((-12.4, -12), (-15.4, -10, -14, -5, -15.2, -2), ferme=False),
            ombre,
            0.75,
        )
        ovale(-15.3, -1.6, 0.7, 1.4, bord, 12)
        patte(-10, peau)
        patte(8.4, peau)
        corps = courbe(
            (-12.8, -10),
            (-13, -15.6, -7, -15.8, -2, -14.6),
            (2, -13.8, 5, -16.8, 9, -15.6),
            (13, -14.4, 13.4, -9, 11, -6.6),
            (6, -3.6, -3, -3.4, -8, -5),
            (-11.5, -5.8, -12.8, -7.6, -12.8, -10),
        )
        remplir(corps, degrade(-16, -4, "#807E8A", peau, ombre))
        trait(corps, bord, 0.3)
        # Tête et grandes cornes en croissant
        cou = courbe(
            (8.5, -15), (12, -15.6, 14.5, -14, 15.5, -12), (14, -9, 12, -7, 10, -7)
        )
        remplir(cou, peau)

        def corne(dx, dy, couleur):
            forme = courbe(
                (14.4 + dx, -13.4 + dy),
                (13 + dx, -18.6 + dy, 8 + dx, -20 + dy, 4.6 + dx, -18.2 + dy),
                (8.4 + dx, -18.4 + dy, 11.4 + dx, -16.4 + dy, 12.2 + dx, -12.6 + dy),
            )
            remplir(forme, couleur)
            trait(forme, "#4A4234", 0.25)
            if detail:
                for p, q in (
                    ((13.6, -15.6), (11.9, -15.0)),
                    ((12.2, -17.4), (10.9, -16.6)),
                    ((10.4, -18.6), (9.6, -17.8)),
                ):
                    ligne(p[0] + dx, p[1] + dy, q[0] + dx, q[1] + dy, "#6E644E", 0.18)

        corne(3.2, -0.6, "#A89C80")
        tete = courbe(
            (11.5, -13),
            (13, -15.4, 17, -14.6, 18.4, -12),
            (19.8, -9.8, 21.6, -8, 21, -6.2),
            (20, -4.6, 17.6, -5, 16.6, -6.6),
            (14.6, -8, 12, -10, 11.5, -13),
        )
        remplir(tete, peau)
        trait(tete, bord, 0.3)
        ovale(19.6, -6.4, 1.8, 1.35, "#9C949C", 30)
        disque(20.3, -6.6, 0.35, bord)
        corne(0, 0, "#D8CCA8")
        oreille = courbe(
            (13, -12.6),
            (10.5, -13.4, 8.6, -12.4, 8.2, -11),
            (10, -10, 12, -10.6, 13, -12.6),
        )
        remplir(oreille, ombre)
        trait(oreille, bord, 0.25)
        disque(16.4, -11.4, 0.55, "#0C0A0E")
        disque(16.55, -11.55, 0.17, "#FFFFFF")
        # Enfant assis, jouant de la flûte
        trait(
            courbe((-1.2, -16), (1.6, -14.5, 2.4, -12, 2.0, -9.4), ferme=False),
            "#3A4E7A",
            1.7,
        )
        ovale(2.3, -9.0, 1.0, 0.6, "#E0A878", 15)
        buste = courbe(
            (-3.2, -14.8),
            (-3.6, -18, -2.8, -20.6, -1.2, -21),
            (0.4, -21.2, 1.2, -19.6, 1.2, -17.6),
            (1.2, -16, 0.8, -15, 0.2, -14.6),
        )
        remplir(buste, degrade(-21, -14.6, "#E8552E", "#B8301C"))
        disque(-0.6, -22.4, 1.7, "#EAB98C")
        disque(0.2, -22.4, 0.22, "#181014")
        ligne(0.2, -21.3, 5.8, -20.4, "#C9A456", 0.6)
        for i in range(3):
            disque(2.6 + i * 1.0, -20.9 + i * 0.16, 0.14, "#5A4018")
        trait(arc(-1.0, -19.4, 1.4, -17.6, 2.8, -20.6), "#C93A20", 1.0)
        disque(2.8, -20.7, 0.55, "#EAB98C")
        non_la(-0.8, -23.4, 3.7)
        # Ligne d'eau autour des pattes
        for px in (-10, -6.5, 5, 8.4):
            trait(arc(px - 3, 0.2, px, 1.6, px + 3, 0.2), rgba("#E6F6EE", 210), 0.35)
        painter.restore()

    def diguette_et_riz():
        """Parcelle inondée au premier plan, avec jeunes pousses de riz."""
        eau = courbe(
            (0, 76),
            (14, 75, 30, 79, 37, 86),
            (42, 91, 40, 96, 39, 100),
            (26, 100, 12, 100, 0, 100),
        )
        remplir(eau, degrade(76, 100, "#A9CBA0", "#5E9A7A", "#3A6E58"))
        bord = courbe(
            (0, 76), (14, 75, 30, 79, 37, 86), (42, 91, 40, 96, 39, 100), ferme=False
        )
        trait(bord, "#6E5A30", 2.0)
        trait(bord.translated(0.2, -0.6), "#A8C24E", 0.9)
        alea = random.Random(31)
        for rang in range(6):
            y = 80 + rang * 3.8
            x = 1.5 + (rang % 2) * 1.5
            while x < 37:
                if eau.contains(QPointF(x, y - 0.5)) and not (
                    9 < x < 33 and 83 < y < 94
                ):
                    for i in range(5 if detail else 3):
                        dx = (i - 2) * 0.5
                        trait(
                            arc(
                                x,
                                y,
                                x + dx * 0.3,
                                y - 2.2,
                                x + dx * 1.5,
                                y - 2.6 - alea.uniform(0, 1) + abs(dx),
                            ),
                            alea.choice(("#C5E04A", "#8FBF2E", "#6A9A22")),
                            0.25,
                        )
                    ovale(x, y + 0.2, 1.1, 0.25, rgba("#E6F6EE", 130))
                x += 3.3

    # 1.8 -- Lotus -------------------------------------------------------------

    def feuille_lotus(x, y, rx, ry):
        ovale(x + 0.4, y + 0.5, rx, ry, rgba("#08302C", 110))
        forme = QPainterPath()
        forme.addEllipse(QPointF(x, y), rx, ry)
        forme = forme.subtracted(
            poly((x, y), (x + rx * 1.2, y - ry * 0.55), (x + rx * 1.2, y - ry * 0.05))
        )
        remplir(forme, degrade(y - ry, y + ry, "#7DBA54", "#3F8440", "#2C6236"))
        trait(forme, "#1F4A28", 0.22)
        for i in range(10):
            a = math.radians(20 + i * 34)
            ligne(
                x,
                y,
                x + math.cos(a) * rx * 0.85,
                y + math.sin(a) * ry * 0.85,
                rgba("#C8E89A", 150),
                0.16,
            )
        disque(x, y, rx * 0.09, "#C8E89A")

    def petale(x, y, a, l, larg, clair, fonce):
        painter.save()
        painter.translate(x, y)
        painter.rotate(a)
        forme = courbe(
            (0, 0),
            (larg, -l * 0.15, larg * 1.1, -l * 0.65, 0, -l),
            (-larg * 1.1, -l * 0.65, -larg, -l * 0.15, 0, 0),
        )
        remplir(forme, degrade(-l, 0, fonce, clair, "#FFF2F5"))
        trait(forme, "#B83A6A", 0.14)
        if detail:
            trait(
                arc(0, -l * 0.1, larg * 0.15, -l * 0.5, 0, -l * 0.9),
                rgba("#C8487A", 140),
                0.12,
            )
        painter.restore()

    def lotus(x, y, r):
        for a in (-95, 95, -68, 68):
            petale(x, y, a, r * 1.05, r * 0.36, "#F8A8C4", "#E0447E")
        for a in (-40, 40, 0):
            petale(x, y, a, r * 1.25, r * 0.42, "#F9B4CC", "#E5518A")
        ovale(x, y - r * 0.38, r * 0.34, r * 0.2, "#F6C62E")
        for i in range(-2, 3):
            disque(x + i * r * 0.11, y - r * 0.42, r * 0.04, "#8A9A20")
        for a in (-54, 54, -20, 20):
            petale(x, y + 0.2, a, r * 0.8, r * 0.34, "#FBC4D6", "#EC6A9C")

    def bouton_lotus(x, y, h):
        trait(arc(x - 0.6, y + h * 2.2, x + 0.6, y + h, x, y), "#3F7A34", 0.5)
        petale(x, y, -14, h, h * 0.3, "#F8A8C4", "#D93A74")
        petale(x, y, 14, h, h * 0.3, "#F8A8C4", "#D93A74")
        petale(x, y, 0, h * 1.12, h * 0.32, "#FBC4D6", "#E5518A")

    def jardin_de_lotus():
        for x, y, rx, ry in (
            (47, 96.5, 5.5, 1.8),
            (58, 99, 6.5, 2.0),
            (68, 93, 5.0, 1.6),
            (76, 98, 7.0, 2.3),
            (90, 92, 6.0, 1.9),
            (96, 99, 6.5, 2.1),
            (66, 84, 3.6, 1.0),
            (96, 83, 3.8, 1.1),
            (43, 92, 3.4, 1.0),
        ):
            feuille_lotus(x, y, rx, ry)
        bouton_lotus(64, 90, 3.4)
        bouton_lotus(97.5, 86, 3.2)
        bouton_lotus(42.5, 95, 2.6)
        lotus(52, 96.5, 3.8)
        lotus(73, 95.5, 4.8)
        lotus(90, 91, 4.0)
        lotus(66.5, 83.8, 2.2)

    # 1.9 -- Bambous et lanternes ----------------------------------------------

    def feuille_bambou(x, y, a, l):
        painter.save()
        painter.translate(x, y)
        painter.rotate(a)
        forme = courbe(
            (0, 0),
            (l * 0.3, -l * 0.17, l * 0.7, -l * 0.1, l, 0),
            (l * 0.7, l * 0.08, l * 0.3, l * 0.14, 0, 0),
        )
        remplir(forme, "#4E8A2E" if a % 2 else "#73AA38")
        ligne(0, 0, l * 0.85, 0, "#B8D66A", 0.1)
        painter.restore()

    def bambou(x, y, h, penche, ep, graine):
        alea = random.Random(graine)
        tige = arc(x, y, x, y - h * 0.55, x + penche, y - h)
        trait(tige, "#3A6422", ep + 0.4)
        trait(tige, "#8DB842", ep)
        trait(tige.translated(-ep * 0.22, 0), "#C8E07A", ep * 0.25)
        for i in range(1, 8):
            p = tige.pointAtPercent(i / 8)
            ligne(
                p.x() - ep * 0.65,
                p.y(),
                p.x() + ep * 0.65,
                p.y() + 0.1,
                "#3A6422",
                0.45,
            )
            if i >= 3 and i % 2:
                for _ in range(5):
                    feuille_bambou(
                        p.x(),
                        p.y(),
                        int(alea.uniform(110, 250)),
                        alea.uniform(3.5, 6.5),
                    )
        p = tige.pointAtPercent(1)
        for a in (135, 162, 191, 220, 255):
            feuille_bambou(p.x(), p.y(), a, alea.uniform(4.5, 7))

    def lanterne(x, y, r, couleur):
        """Lanterne de soie de Hội An."""
        ligne(x, y - r * 2.0, x, y - r, "#3A2A1A", 0.18)
        halo = QRadialGradient(QPointF(x, y), r * 2.1)
        halo.setColorAt(0, rgba("#FFE6A0", 120))
        halo.setColorAt(1, rgba("#FFE6A0", 0))
        disque(x, y, r * 2.1, halo)
        g = QRadialGradient(QPointF(x - r * 0.25, y - r * 0.25), r * 1.5)
        g.setColorAt(0, QColor(couleur).lighter(165))
        g.setColorAt(0.55, QColor(couleur))
        g.setColorAt(1, QColor(couleur).darker(160))
        ovale(x, y, r, r * 1.08, g)
        for k in (0.35, 0.72):
            forme = QPainterPath()
            forme.addEllipse(QPointF(x, y), r * k, r * 1.08)
            trait(forme, rgba(QColor(couleur).darker(175).name(), 180), 0.16)
        for yy in (y - r * 1.2, y + r * 0.95):
            remplir(rect(x - r * 0.45, yy, r * 0.9, r * 0.28, 0.2), "#E3A82E")
        for i in range(-2, 3):
            ligne(
                x + i * r * 0.07,
                y + r * 1.25,
                x + i * r * 0.18,
                y + r * 2.2,
                "#F2B93A",
                0.14,
            )

    def guirlande():
        trait(courbe((64, -1), (72, 8, 88, 10, 101, 5), ferme=False), "#3A2A1A", 0.25)
        lanterne(70, 9.5, 2.5, "#D9262B")
        lanterne(79, 13.5, 3.3, "#F28A1E")
        lanterne(88.5, 13, 2.8, "#8E3AA8")
        lanterne(96, 11, 2.4, "#E8B81E")

    # 1.10 -- Aigrettes --------------------------------------------------------

    def aigrette(x, y, e, ailes=1.0):
        painter.save()
        painter.translate(x, y)
        painter.scale(e, e)

        def aile(dx, ech, teinte):
            v = ailes * ech
            forme = courbe(
                (1.8 + dx, -0.4),
                (1.6 + dx, -4.2 * v, -0.6 + dx, -7.2 * v, -4.6 + dx, -8.2 * v),
                (-4.4 + dx, -6.6 * v, -4.2 + dx, -6.0 * v, -3.6 + dx, -5.4 * v),
                (-3.8 + dx, -4.2 * v, -3.4 + dx, -3.4 * v, -2.6 + dx, -2.8 * v),
                (-2.6 + dx, -1.6 * v, -2.0 + dx, -0.6 * v, -1.6 + dx, 0.2),
            )
            remplir(forme, teinte)
            trait(forme, "#7A94A8", 0.18)
            if detail:
                for i in range(4):
                    trait(
                        arc(
                            0.6 + dx - i * 0.4,
                            -0.8 * v,
                            -0.8 + dx - i * 0.5,
                            -3.4 * v - i * 0.4 * v,
                            -3.0 + dx - i * 0.3,
                            -3.6 * v - i * 1.2 * v,
                        ),
                        "#B8CCDA",
                        0.14,
                    )

        aile(1.5, 0.82, "#DCE7EE")
        for dy in (0.5, 0.9):
            ligne(-2.4, dy, -7.8, dy + 0.8, "#2A2A2A", 0.22)
        remplir(poly((-2.4, -0.4), (-5.0, 0.2), (-2.4, 0.8)), "#F4F8FA")
        corps = courbe(
            (-3.0, 0), (-1.5, -1.4, 1.5, -1.4, 3.0, -0.7), (3.4, 0.4, 0.5, 1.5, -3.0, 0)
        )
        remplir(corps, "#FFFFFF")
        trait(corps, "#7A94A8", 0.18)
        cou = courbe((2.4, -0.4), (4.6, -0.1, 3.6, -2.4, 5.4, -2.3), ferme=False)
        trait(cou, "#7A94A8", 0.95)
        trait(cou, "#FFFFFF", 0.68)
        disque(5.6, -2.3, 0.72, "#FFFFFF")
        remplir(poly((6.1, -2.65), (8.8, -1.9), (6.0, -1.85)), "#F2B01E")
        disque(5.9, -2.45, 0.18, "#141414")
        aile(0.0, 1.0, "#FFFFFF")
        painter.restore()

    # 1.11 -- Drapeau ----------------------------------------------------------

    def drapeau():
        x0, y0, larg, haut = 8.0, 6.5, 23.0, 15.4

        def onde(t):
            return math.sin(t * math.pi * 2.2) * 1.15 * t

        pts = [i / 20 for i in range(21)]
        tissu = poly(
            *[(x0 + t * larg, y0 + onde(t)) for t in pts],
            *[(x0 + t * larg, y0 + haut + onde(t)) for t in reversed(pts)]
        )
        ligne(x0 - 0.5, y0 - 1.5, x0 - 0.5, 55, "#5E4024", 0.9)
        ligne(x0 - 0.7, y0 - 1.5, x0 - 0.7, 55, "#D9B87C", 0.3)
        disque(x0 - 0.5, y0 - 2.1, 0.95, "#E3B53B")
        remplir(tissu, "#DA251D")
        etoile(x0 + larg / 2, y0 + haut / 2 + onde(0.5), haut * 0.31, "#FFFF00")
        plis = QLinearGradient(x0, 0, x0 + larg, 0)
        for t, c in (
            (0, rgba("#000000", 0)),
            (0.22, rgba("#FFFFFF", 55)),
            (0.45, rgba("#000000", 45)),
            (0.68, rgba("#000000", 0)),
            (0.82, rgba("#FFFFFF", 45)),
            (1, rgba("#000000", 55)),
        ):
            plis.setColorAt(t, c)
        remplir(tissu, plis)
        trait(tissu, rgba("#4A0A0A", 150), 0.25)

    # 1.12 -- Composition ------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipPath(rect(0, 0, 100, 100, 3), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        if avec_drapeau:
            drapeau()
        baie()
        jonque(49, 61, 0.92)
        rizieres()
        bambou(97, 86, 55, -5, 1.6, 3)
        bambou(99.5, 88, 42, -2, 1.3, 4)
        pagode(80, 80)
        diguette_et_riz()
        buffle(19, 92, 0.86)
        sampan(56, 80)
        jardin_de_lotus()
        guirlande()
        aigrette(43, 17, 1.0, 1.0)
        aigrette(55, 12, 0.7, 0.7)
        aigrette(37, 30, 0.55, -0.45)
    finally:
        painter.restore()
