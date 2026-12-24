################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.215 – Somalie                                                            #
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
)

# 1 -- Fonction de création du dessin ------------------------------------------


def draw_somalia_icon(
    painter: QPainter,
    centre: QPointF,
    taille: float,
    avec_ciel: bool = True,
):
    """
    Dessine la Somalie dans une zone locale de 100 x 100.

    Vieux Mogadiscio à l'heure dorée, en trois plans : la ville de pierre
    corallienne et son minaret, le phare sur sa jetée, puis un grand boutre
    au premier plan. Le soleil couchant vient de la droite.

    Sous 96 px, les petits détails sont omis pour garder des formes lisibles.
    """

    detail = taille >= 96
    HORIZON = 63.0

    # 1.1 -- Outils de dessin --------------------------------------------------

    def poly(*points):
        path = QPainterPath(QPointF(*points[0]))
        for point in points[1:]:
            path.lineTo(*point)
        path.closeSubpath()
        return path

    def rect(x, y, largeur, hauteur):
        path = QPainterPath()
        path.addRect(QRectF(x, y, largeur, hauteur))
        return path

    def arc(x1, y1, cx, cy, x2, y2):
        path = QPainterPath(QPointF(x1, y1))
        path.quadTo(QPointF(cx, cy), QPointF(x2, y2))
        return path

    def rgba(couleur, alpha):
        q = QColor(couleur)
        q.setAlpha(alpha)
        return q

    def degrade(x1, y1, x2, y2, *arrets):
        """Dégradé linéaire défini par des couples (position, couleur)."""
        g = QLinearGradient(x1, y1, x2, y2)
        for position, couleur in arrets:
            g.setColorAt(position, QColor(couleur))
        return g

    def remplir(path, couleur):
        painter.fillPath(
            path, QBrush(QColor(couleur) if isinstance(couleur, str) else couleur)
        )

    def trait(path, couleur, epaisseur):
        pen = QPen(QColor(couleur), epaisseur)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        painter.strokePath(path, pen)

    def ligne(x1, y1, x2, y2, couleur, epaisseur):
        path = QPainterPath(QPointF(x1, y1))
        path.lineTo(x2, y2)
        trait(path, couleur, epaisseur)

    def ovale(x, y, rx, ry, couleur):
        path = QPainterPath()
        path.addEllipse(QPointF(x, y), rx, ry)
        remplir(path, couleur)

    def halo(x, y, rayon, couleur):
        g = QRadialGradient(QPointF(x, y), rayon)
        g.setColorAt(0, couleur)
        g.setColorAt(1, rgba(couleur, 0))
        ovale(x, y, rayon, rayon, g)

    def arche(x, y, largeur, hauteur, couleur):
        """Ouverture à arc brisé."""
        p = QPainterPath(QPointF(x, y + hauteur))
        p.lineTo(x, y + largeur * 0.6)
        p.quadTo(x, y + largeur * 0.15, x + largeur / 2, y)
        p.quadTo(x + largeur, y + largeur * 0.15, x + largeur, y + largeur * 0.6)
        p.lineTo(x + largeur, y + hauteur)
        p.closeSubpath()
        remplir(p, couleur)

    # 1.2 -- Ciel et soleil couchant -------------------------------------------

    def ciel():
        if avec_ciel:
            fond = degrade(
                0,
                0,
                0,
                HORIZON,
                (0.0, "#1E2F5C"),
                (0.35, "#4A4F7E"),
                (0.62, "#A8627A"),
                (0.82, "#EE8F62"),
                (1.0, "#FFD08A"),
            )
        else:
            fond = QColor("#6E9BA3")
        painter.fillRect(QRectF(0, 0, 100, HORIZON + 1), QBrush(fond))
        if not avec_ciel:
            return

        halo(76, 55, 34, rgba("#FFD58A", 170))
        ovale(76, 55, 9.5, 9.5, "#FFEBB8")

        # Quelques longs nuages, éclairés par-dessous.
        for x, y, l, h, couleur in (
            (38, 14, 46, 2.0, "#6B5C8A"),
            (60, 25, 44, 2.4, "#9A6584"),
            (-6, 31, 38, 1.8, "#8C5F80"),
            (56, 51, 40, 1.3, "#D9745F"),
        ):
            p = QPainterPath(QPointF(x, y))
            p.cubicTo(x + l * 0.3, y - h * 1.6, x + l * 0.7, y - h, x + l, y)
            p.cubicTo(x + l * 0.65, y + h * 0.35, x + l * 0.3, y + h * 0.35, x, y)
            remplir(p, rgba(couleur, 210))
            trait(
                arc(
                    x + l * 0.12,
                    y + 0.2,
                    x + l * 0.5,
                    y + h * 0.45,
                    x + l * 0.88,
                    y + 0.2,
                ),
                rgba("#FFC58E", 170),
                0.35,
            )

        if detail:
            for x, y, e in ((47, 27, 1.0), (54, 22, 0.7), (58, 30, 0.55)):
                trait(
                    arc(x - 3 * e, y + 0.4 * e, x - e, y - 1.8 * e, x, y),
                    "#2A2444",
                    0.55 * e,
                )
                trait(
                    arc(x, y, x + e, y - 1.8 * e, x + 3 * e, y + 0.4 * e),
                    "#2A2444",
                    0.55 * e,
                )

    # 1.3 -- Mer ---------------------------------------------------------------

    def mer():
        remplir(
            rect(0, HORIZON, 100, 100 - HORIZON),
            degrade(
                0,
                HORIZON,
                0,
                100,
                (0.0, "#C9857A"),
                (0.14, "#5C6F8C"),
                (0.5, "#25587A"),
                (1.0, "#0F2E4E"),
            ),
        )

        alea = random.Random(215)

        def reflet(x, y1, y2, demi, couleur, alpha):
            """Colonne de traits horizontaux qui s'élargit vers le bas."""
            y = y1
            while y < y2:
                t = (y - y1) / (y2 - y1)
                d = demi * (0.6 + t)
                cx = x + alea.uniform(-d, d) * 0.5
                l = alea.uniform(0.5, 1.0) * d
                ligne(
                    cx - l,
                    y,
                    cx + l,
                    y,
                    rgba(couleur, int(alpha * (1 - 0.6 * t))),
                    0.35 + 0.45 * t,
                )
                y += 1.1 + 1.3 * t

        reflet(76, HORIZON + 2, 99, 6.0, "#FFD99A", 240)
        reflet(14, 70, 85, 5.5, "#F2C9A0", 120)
        reflet(34, 70, 87, 1.8, "#F6DDBA", 130)
        reflet(91, 71, 90, 2.0, "#F4EBD8", 130)

        for _ in range(70 if detail else 14):
            y = alea.uniform(HORIZON + 3, 99)
            x = alea.uniform(-3, 100)
            l = 1.5 + (y - HORIZON) * 0.14
            trait(
                arc(x, y, x + l / 2, y - 0.5, x + l, y),
                rgba(alea.choice(("#8FB7C4", "#0B2440")), 110),
                0.4,
            )

    # 1.4 -- Ville ancienne, minaret et mosquée --------------------------------

    def maison(x, haut, largeur, mur, ombre, fenetres=2, porte=False):
        """Bloc à toit plat : face à l'ombre à gauche, face éclairée à droite."""
        base = 68
        flanc = largeur * 0.24
        remplir(rect(x, haut, flanc, base - haut), ombre)
        remplir(rect(x + flanc, haut, largeur - flanc, base - haut), mur)
        remplir(rect(x - 0.4, haut - 1.1, largeur + 0.8, 1.3), mur)
        for i in range(int(largeur // 3)):
            remplir(rect(x + 0.6 + i * 3, haut - 2.2, 1.3, 1.2), mur)

        if not detail:
            return
        pas = (largeur - flanc) / (fenetres + 1)
        for i in range(fenetres):
            cx = x + flanc + pas * (i + 1)
            arche(cx - 1.25, haut + 3, 2.5, 5, "#FBE3BE")
            arche(cx - 0.85, haut + 3.6, 1.7, 4.4, "#3A2F4D")
        if porte:
            cx = x + flanc + (largeur - flanc) / 2
            arche(cx - 2.4, base - 9, 4.8, 9, "#FBE3BE")
            arche(cx - 1.8, base - 8.1, 3.6, 8.1, "#4A2F2C")
            ligne(cx, base - 6.8, cx, base, "#D39A63", 0.35)

    def minaret():
        x = 34
        remplir(
            poly((x - 3, 68), (x - 2.1, 27), (x + 2.1, 27), (x + 3, 68)),
            degrade(
                x - 3,
                0,
                x + 3,
                0,
                (0.0, "#8E6675"),
                (0.45, "#D9B39A"),
                (1.0, "#FFEBC6"),
            ),
        )
        # Deux galeries, lanternon et coupole.
        for y, demi in ((41, 4.3), (27, 3.7)):
            remplir(rect(x - demi, y, demi * 2, 1.5), "#FBE3BE")
            remplir(
                poly(
                    (x - demi + 0.4, y + 1.5),
                    (x + demi - 0.4, y + 1.5),
                    (x + 2.2, y + 3.2),
                    (x - 2.2, y + 3.2),
                ),
                "#9C7078",
            )
        remplir(rect(x - 1.7, 22.5, 3.4, 4.5), "#EBC6A4")
        arche(x - 0.7, 23.3, 1.4, 3.7, "#3A2F4D")
        coupole = QPainterPath(QPointF(x - 2.4, 22.6))
        coupole.cubicTo(x - 2.4, 19.8, x - 0.6, 19.2, x, 17.8)
        coupole.cubicTo(x + 0.6, 19.2, x + 2.4, 19.8, x + 2.4, 22.6)
        coupole.closeSubpath()
        remplir(coupole, "#FFE3B4")
        ligne(x, 18, x, 15.2, "#FFD58A", 0.5)
        ovale(x, 15.2, 0.6, 0.6, "#FFD58A")
        for y in (32, 48):
            arche(x - 0.75, y, 1.5, 4.5, "#4A3552")

    def ville():
        # Arrière-plan voilé par l'air chaud.
        for x, y, l in (
            (-2, 48, 11),
            (12, 44, 10),
            (25, 52, 9),
            (38, 50, 10),
            (47, 56, 9),
        ):
            remplir(rect(x, y, l, 68 - y), "#8D5F7C")
            remplir(rect(x, y, l, 0.7), "#D08A80")

        maison(-2, 50, 16, "#E9BE9B", "#A87880", fenetres=2)
        # Mosquée : dôme posé sur son propre bâtiment, à côté du minaret.
        dome = QPainterPath(QPointF(15, 54))
        dome.cubicTo(15, 46.5, 20, 45, 22, 43.5)
        dome.cubicTo(24, 45, 29, 46.5, 29, 54)
        dome.closeSubpath()
        remplir(
            dome,
            degrade(15, 0, 29, 0, (0.0, "#8E6675"), (0.6, "#EBC6A4"), (1.0, "#FFEBC6")),
        )
        ligne(22, 43.8, 22, 41, "#FFD58A", 0.5)
        ovale(22, 41, 0.55, 0.55, "#FFD58A")
        maison(13, 53.5, 18, "#F6D4AC", "#B4848A", fenetres=3)
        minaret()
        maison(37, 57, 14, "#EDC29C", "#A87880", fenetres=2)
        maison(5, 60, 12, "#FFE1B8", "#C29090", fenetres=0, porte=True)

        # Muraille du front de mer : la ville repose sur la terre ferme.
        remplir(
            poly((-1, 66.5), (53, 66.5), (57, 71), (-1, 71)),
            degrade(0, 66.5, 0, 71, (0.0, "#B98274"), (1.0, "#4B364E")),
        )
        ligne(0, 66.6, 53, 66.6, "#FFD9A8", 0.6)

    def palmier(x, pied, hx, hy, e):
        couleur = "#1F2F3D"
        tronc = arc(x, pied, x - 0.5 * e, (pied + hy) / 2, hx, hy)
        trait(tronc, couleur, 1.5 * e)
        for dx, dy in ((-10, 3), (-9, -3), (-4, -7), (3, -7), (9, -3), (10, 3)):
            bx, by = hx + dx * e, hy + dy * e
            cx, cy = hx + dx * 0.45 * e, hy + (dy - 5) * e
            feuille = QPainterPath(QPointF(hx, hy))
            feuille.quadTo(cx, cy, bx, by)
            feuille.quadTo(cx, cy + 3.2 * e, hx, hy)
            remplir(feuille, couleur)

    # 1.5 -- Phare sur sa jetée ------------------------------------------------

    def phare():
        x = 91
        remplir(poly((77, 71), (83, 66), (101, 65), (101, 72)), "#3D3150")
        ligne(83, 66.1, 100, 65.1, "#E59A73", 0.6)

        remplir(
            poly((x - 3.2, 66), (x - 2, 34), (x + 2, 34), (x + 3.2, 66)),
            degrade(
                x - 3.2,
                0,
                x + 3.2,
                0,
                (0.0, "#FFF6E4"),
                (0.4, "#E8D7D0"),
                (1.0, "#8B7A98"),
            ),
        )
        arche(x - 0.9, 60.5, 1.8, 5.5, "#3A2F4D")
        for y in (41, 50):
            remplir(rect(x - 0.6, y, 1.2, 2.6), "#4A3A5C")
        remplir(rect(x - 3.6, 33, 7.2, 1.4), "#2F2846")
        halo(x, 29.5, 10, rgba("#FFE9A8", 150))
        remplir(rect(x - 2, 27, 4, 6), "#FFF0B0")
        for dx in (-2, 0, 2):
            ligne(x + dx, 27, x + dx, 33, "#2F2846", 0.45)
        remplir(poly((x - 3, 27.2), (x, 23), (x + 3, 27.2)), "#B8433F")
        ligne(x, 23, x, 21, "#2F2846", 0.55)

    # 1.6 -- Boutre ------------------------------------------------------------

    def boutre():
        ovale(58, 89.5, 24, 2.2, rgba("#061B30", 130))

        # Mât (derrière la voile).
        ligne(57, 84, 55.6, 53, "#3B2630", 1.3)

        # Voile latine : amure en bas à l'avant, pic en haut à l'arrière.
        voile = QPainterPath(QPointF(35, 74))
        voile.lineTo(69, 34)
        voile.cubicTo(75, 48, 74, 65, 69, 79)
        voile.cubicTo(57, 80.5, 46, 78, 35, 74)
        remplir(
            voile,
            degrade(
                40, 76, 72, 56, (0.0, "#C9A8A4"), (0.45, "#F7E3C6"), (1.0, "#FFF6DF")
            ),
        )
        painter.save()
        painter.setClipPath(voile, Qt.ClipOperation.IntersectClip)
        for bx, by in ((43, 78), (52, 80), (61, 81)):
            trait(
                arc(69, 34, (69 + bx) / 2 + 6, (34 + by) / 2, bx, by),
                rgba("#9A6F6C", 110),
                0.4,
            )
        painter.restore()
        ligne(33.5, 75.8, 70.5, 32.3, "#4A2E2C", 1.1)

        # Coque : étrave élancée à gauche, poupe haute à droite.
        coque = QPainterPath(QPointF(28, 77))
        coque.cubicTo(38, 82.5, 58, 84, 75, 80)
        coque.lineTo(82, 75.5)
        coque.lineTo(80.5, 83)
        coque.cubicTo(74, 90.5, 48, 93, 38, 86)
        coque.cubicTo(33, 83, 31, 80.5, 28, 77)
        remplir(
            coque,
            degrade(
                0, 77, 0, 91, (0.0, "#9A5B3E"), (0.55, "#59303A"), (1.0, "#24182E")
            ),
        )
        trait(arc(28.5, 77.4, 54, 87.5, 81.7, 76), "#FFC987", 0.9)
        if detail:
            trait(arc(34, 82.8, 56, 91, 80, 80.5), "#D99060", 0.45)

        # Pilote à la barre.
        ovale(75.5, 75.3, 1.2, 1.3, "#241A2C")
        remplir(poly((73.8, 81), (74.4, 77), (76.8, 77), (77.4, 80.5)), "#241A2C")

    # 1.7 -- Drapeau de la Somalie ---------------------------------------------

    def drapeau():
        x, y, l, h = 5, 5, 19.5, 13
        ligne(x, y - 0.8, x, y + h + 6, "#F3E2C4", 0.8)
        ovale(x, y - 1.2, 0.8, 0.8, "#FFD58A")

        tissu = QPainterPath(QPointF(x, y))
        tissu.cubicTo(x + l * 0.33, y - 1.3, x + l * 0.66, y + 1.3, x + l, y)
        tissu.lineTo(x + l, y + h)
        tissu.cubicTo(x + l * 0.66, y + h + 1.3, x + l * 0.33, y + h - 1.3, x, y + h)
        tissu.closeSubpath()
        remplir(tissu, "#4189DD")

        cx, cy = x + l / 2, y + h / 2
        points = []
        for i in range(10):
            a = math.radians(-90 + i * 36)
            r = 4.2 if i % 2 == 0 else 4.2 * 0.382
            points.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        remplir(poly(*points), "#FFFFFF")

    # 1.8 -- Composition générale ----------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        mer()
        ville()
        palmier(3, 68, 6, 45, 0.8)
        palmier(48, 68, 46, 49, 0.62)
        phare()
        boutre()
        drapeau()
    finally:
        painter.restore()
