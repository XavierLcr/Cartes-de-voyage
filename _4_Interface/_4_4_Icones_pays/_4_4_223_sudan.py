################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.223 – Soudan                                                             #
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


def draw_sudan_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Dessine le Soudan dans une zone locale de 100 x 100.

    La nécropole royale de Méroé, au royaume de Koush : pyramides étroites et
    très pentues, certaines décapitées, précédées de leur chapelle à pylône.
    Au loin, le Nil et sa palmeraie ; au premier plan, les dunes, deux
    dromadaires et leur guide en jalabiya, un acacia et des blocs sculptés.

    Chaque pyramide est construite à partir de ses quatre coins de base et de
    son sommet : arêtes et assises se raccordent donc exactement d'une face à
    l'autre. Les textures et les menus détails s'adaptent à la taille.
    """

    densite = max(0.25, min(1.0, taille / 380))

    HORIZON = 60.0

    # 1.1 -- Outils géométriques et colorimétriques ----------------------------

    def poly(*points):
        path = QPainterPath(QPointF(*points[0]))
        for p in points[1:]:
            path.lineTo(*p)
        path.closeSubpath()
        return path

    def rect(x, y, largeur, hauteur):
        return poly(
            (x, y), (x + largeur, y), (x + largeur, y + hauteur), (x, y + hauteur)
        )

    def courbe(depart, *segments):
        path = QPainterPath(QPointF(*depart))
        for segment in segments:
            path.cubicTo(*segment)
        path.closeSubpath()
        return path

    def rgba(couleur, alpha=255):
        q = QColor(couleur)
        q.setAlpha(alpha)
        return q

    def degrade(y1, y2, *couleurs):
        g = QLinearGradient(0, y1, 0, y2)
        for i, couleur in enumerate(couleurs):
            g.setColorAt(i / (len(couleurs) - 1), QColor(couleur))
        return g

    def remplir(path, couleur):
        brosse = QBrush(QColor(couleur) if isinstance(couleur, str) else couleur)
        painter.fillPath(path, brosse)

    def trait(path, couleur, epaisseur):
        pen = QPen(QColor(couleur), epaisseur)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        painter.strokePath(path, pen)

    def ligne(x1, y1, x2, y2, couleur, epaisseur):
        path = QPainterPath(QPointF(x1, y1))
        path.lineTo(x2, y2)
        trait(path, couleur, epaisseur)

    def arc(x1, y1, cx, cy, x2, y2, couleur, epaisseur):
        path = QPainterPath(QPointF(x1, y1))
        path.quadTo(QPointF(cx, cy), QPointF(x2, y2))
        trait(path, couleur, epaisseur)

    def ovale(x, y, rx, ry, couleur):
        path = QPainterPath()
        path.addEllipse(QPointF(x, y), rx, ry)
        remplir(path, couleur)

    def halo(x, y, rx, ry, couleur):
        painter.save()
        painter.translate(x, y)
        painter.scale(rx / 10, ry / 10)
        g = QRadialGradient(QPointF(0, 0), 10)
        g.setColorAt(0, couleur)
        g.setColorAt(1, rgba(couleur, 0))
        ovale(0, 0, 10, 10, g)
        painter.restore()

    def entre(p, q, t):
        return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)

    def profil(fonction, bas=102):
        """Surface située sous une crête décrite par y = fonction(x)."""
        points = [(x, fonction(x)) for x in range(-2, 103, 2)]
        return poly(*points, (102, bas), (-2, bas)), points

    def dune(fonction, couleurs, graine, nombre):
        surface, points = profil(fonction)
        haut = min(y for _, y in points)
        remplir(surface, degrade(haut, min(101, haut + 22), *couleurs))
        alea = random.Random(graine)
        painter.save()
        painter.setClipPath(surface, Qt.ClipOperation.IntersectClip)
        for _ in range(int(nombre * densite) + 10):
            x, y = alea.uniform(-4, 102), alea.uniform(haut, min(101, haut + 24))
            l = alea.uniform(2, 6)
            arc(x, y, x + l / 2, y - 0.7, x + l, y + 0.15, rgba("#9A5232", 100), 0.2)
            arc(
                x,
                y + 0.32,
                x + l / 2,
                y - 0.38,
                x + l,
                y + 0.47,
                rgba("#FFDCA0", 130),
                0.2,
            )
        for _ in range(int(nombre * 2 * densite)):
            x, y = alea.uniform(0, 100), alea.uniform(haut, 101)
            ovale(x, y, 0.13, 0.09, rgba(alea.choice(("#8A4A30", "#FFE0A8")), 170))
        painter.restore()
        crete = QPainterPath(QPointF(*points[0]))
        for p in points[1:]:
            crete.lineTo(*p)
        trait(crete, "#FFDFA6", 0.4)

    # 1.2 -- Ciel de Nubie -----------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, HORIZON),
            degrade(0, HORIZON, "#234E83", "#4E84AC", "#99BEC2", "#F3D29A", "#F5AE6A"),
        )
        halo(78, 24, 32, 26, rgba("#FFE5A6", 180))
        ovale(78, 24, 5.8, 5.8, "#FFF3C9")
        alea = random.Random(2230)
        for x, y, l in (
            (-8, 29, 38),
            (37, 12, 40),
            (61, 38, 46),
            (8, 44, 30),
            (84, 9, 24),
        ):
            for k in range(3):
                xx = x + alea.uniform(-3, 5)
                arc(
                    xx,
                    y + k * 1.1,
                    xx + l * 0.5,
                    y - 1.5 + k * 1.1,
                    xx + l * (0.85 - k * 0.15),
                    y + k * 1.2,
                    rgba("#FFF0DA", 115 - k * 30),
                    0.85 - k * 0.2,
                )
        # Vol d'ibis : ailes blanches, tête et bec recourbé sombres.
        for x, y, e in ((43, 24, 1.0), (50, 28, 0.8), (37, 30, 0.7)):
            for s in (-1, 1):
                arc(
                    x,
                    y,
                    x + s * 1.6 * e,
                    y - 2.0 * e,
                    x + s * 3.4 * e,
                    y - 0.6 * e,
                    "#FBF5EA",
                    0.65 * e,
                )
                ligne(
                    x + s * 2.8 * e,
                    y - 1.0 * e,
                    x + s * 3.4 * e,
                    y - 0.6 * e,
                    "#1F2430",
                    0.55 * e,
                )
            ovale(x, y + 0.2 * e, 0.9 * e, 0.5 * e, "#FBF5EA")
            arc(
                x - 0.7 * e,
                y,
                x - 1.9 * e,
                y - 0.3 * e,
                x - 2.2 * e,
                y + 0.9 * e,
                "#1F2430",
                0.35 * e,
            )

    # 1.3 -- Lointains : collines de grès, Nil et palmeraie -------------------

    def lointain():
        remplir(
            poly(
                (-2, HORIZON),
                (-2, 52),
                (4, 51),
                (8, 47),
                (19, 47),
                (23, 52),
                (31, 55),
                (44, 54),
                (49, 51),
                (58, 51),
                (63, 56),
                (72, 55),
                (79, 49),
                (89, 49),
                (94, 53),
                (102, 52),
                (102, HORIZON),
            ),
            degrade(47, HORIZON, "#B98072", "#C4927C", "#D9AE88"),
        )
        for x1, x2, y in (
            (8, 19, 49),
            (7, 20.5, 51.5),
            (49, 58, 53),
            (79, 89, 51),
            (77.5, 91, 53.5),
        ):
            ligne(x1, y, x2, y, rgba("#8E5A58", 130), 0.3)

        remplir(
            rect(-2, HORIZON - 1, 104, 14),
            degrade(HORIZON - 1, HORIZON + 9, "#8E9452", "#C99B62"),
        )
        remplir(
            rect(-2, HORIZON + 0.6, 104, 2.2),
            degrade(HORIZON + 0.6, HORIZON + 2.8, "#B9D8D4", "#4C8EA6"),
        )
        alea = random.Random(2231)
        for _ in range(int(60 * densite) + 10):
            x = alea.uniform(-1, 99)
            ligne(
                x,
                HORIZON + alea.uniform(0.9, 2.5),
                x + alea.uniform(0.6, 2.2),
                HORIZON + 1.7,
                rgba("#F2FFFA", 150),
                0.18,
            )
        for _ in range(int(70 * densite) + 25):
            x = alea.uniform(-1, 101)
            pied = HORIZON + alea.uniform(-0.2, 0.6)
            h = alea.uniform(1.4, 3.4)
            ligne(x, pied, x + 0.2, pied - h, "#5C4634", 0.25)
            for dx, dy in (
                (-1.3, 0.5),
                (-0.8, -0.6),
                (0, -0.9),
                (0.9, -0.6),
                (1.3, 0.5),
            ):
                arc(
                    x + 0.2,
                    pied - h,
                    x + 0.2 + dx * 0.5,
                    pied - h + dy - 0.4,
                    x + 0.2 + dx,
                    pied - h + dy,
                    "#3F5A34",
                    0.35,
                )
        # Felouque sur le Nil.
        remplir(poly((20, 61.5), (26, 61.5), (24.8, 62.6), (21.2, 62.6)), "#5A3428")
        remplir(poly((22.6, 61.3), (22.6, 55.8), (25.8, 60.6)), "#FFF4DC")

    # 1.4 -- Pyramides de Méroé ------------------------------------------------

    def pyramide(x, base, a, h, graine, coupe=1.0, chapelle=False, lointaine=False):
        """
        x, base : coin avant gauche ; a : côté ; h : hauteur totale ;
        coupe : part de la hauteur conservée (1 = sommet intact).
        """
        fuite, montee = a * 0.42, a * 0.13
        fl, fr = (x, base), (x + a, base)
        br, bl = (x + a + fuite, base - montee), (x + fuite, base - montee)
        sommet = (x + (a + fuite) / 2, base - montee / 2 - h)
        hfl, hfr, hbr, hbl = (entre(p, sommet, coupe) for p in (fl, fr, br, bl))

        clair = ("#F2BC80", "#D98E5C", "#A96244")
        sombre = ("#A9644B", "#8B4C3E", "#66373A")
        if lointaine:
            clair = ("#E8B68C", "#D29A76", "#B07C66")
            sombre = ("#B27E6E", "#9C6A61", "#805458")
        ovale(
            x + a * 0.85,
            base - montee * 0.3,
            a * 0.85,
            montee * 0.6,
            rgba("#6A3428", 95),
        )
        face, cote = poly(fl, fr, hfr, hfl), poly(fr, br, hbr, hfr)
        remplir(face, degrade(sommet[1], base, *clair))
        remplir(cote, degrade(sommet[1], base, *sombre))

        # Assises : mêmes hauteurs relatives sur les deux faces.
        alea = random.Random(graine)
        assises = max(7, int(h / 1.35))
        for i in range(1, assises):
            t = i / assises
            if t >= coupe:
                break
            g, m, d = entre(fl, sommet, t), entre(fr, sommet, t), entre(br, sommet, t)
            ligne(*g, *m, rgba("#7E4532", 150), 0.2)
            ligne(g[0], g[1] + 0.22, m[0], m[1] + 0.22, rgba("#FFD8A4", 110), 0.16)
            ligne(*m, *d, rgba("#4E2A30", 160), 0.2)
            # Joints verticaux en quinconce et pierres manquantes.
            t2 = min(coupe, (i + 1) / assises)
            g2, m2 = entre(fl, sommet, t2), entre(fr, sommet, t2)
            blocs = max(2, int((m[0] - g[0]) / 1.9))
            for k in range(blocs):
                u = (k + 0.3 + 0.5 * (i % 2)) / blocs
                p, q = entre(g, m, u), entre(g2, m2, u)
                ligne(*p, *q, rgba("#86482F", 110), 0.15)
                if alea.random() < 0.06 * densite:
                    v = u + 0.7 / blocs
                    if v < 1:
                        remplir(
                            poly(p, entre(g, m, v), entre(g2, m2, v), q),
                            rgba("#7A3F30", 120),
                        )

        # Tores d'angle, caractéristiques de Méroé.
        for bas, haut, couleur in (
            (fl, hfl, "#FFD9A8"),
            (fr, hfr, "#FFE6BC"),
            (br, hbr, "#8E5448"),
        ):
            ligne(*bas, *haut, couleur, max(0.25, a * 0.028))
        ligne(*fl, *fr, rgba("#5A2E28", 180), 0.3)

        if coupe < 1:
            # Plate-forme d'arasement et pierres restées en place.
            remplir(poly(hfl, hfr, hbr, hbl), "#F7CE96")
            trait(poly(hfl, hfr, hbr, hbl), "#8E5138", 0.2)
            for k in range(5):
                u = alea.uniform(0.05, 0.8)
                p = entre(
                    entre(hfl, hfr, u), entre(hbl, hbr, u), alea.uniform(0.15, 0.7)
                )
                remplir(
                    rect(p[0], p[1] - 0.8, a * 0.08, 0.8),
                    alea.choice(("#D6925F", "#B97650")),
                )
        if chapelle:
            chapelle_pylone(x + a / 2, base + 0.9, a * 0.74, h * 0.27)

    def chapelle_pylone(axe, base, largeur, hauteur):
        """Chapelle funéraire : deux môles talutés encadrant la porte."""
        demi = largeur / 2
        porte = largeur * 0.11
        for s in (-1, 1):
            mole = poly(
                (axe + s * demi, base),
                (axe + s * demi * 0.87, base - hauteur),
                (axe + s * porte, base - hauteur),
                (axe + s * porte, base),
            )
            remplir(
                mole, degrade(base - hauteur, base, "#FFD29A", "#DD965F", "#B36A46")
            )
            trait(mole, "#7A402E", 0.25)
            # Corniche à gorge posée sur chaque môle.
            gorge = poly(
                (axe + s * demi * 0.87, base - hauteur),
                (axe + s * demi * 0.94, base - hauteur - 1.1),
                (axe + s * porte * 0.7, base - hauteur - 1.1),
                (axe + s * porte, base - hauteur),
            )
            remplir(gorge, "#FFE0B0")
            trait(gorge, "#7A402E", 0.22)
            # Relief gravé : souveraine debout face à la porte, lance levée.
            cx, e = axe + s * demi * 0.48, hauteur / 10
            encre = rgba("#8A4630", 220)
            ovale(cx, base - 7.0 * e, 0.75 * e, 0.8 * e, encre)
            remplir(
                poly(
                    (cx - 0.7 * e, base - 6.2 * e),
                    (cx + 0.7 * e, base - 6.2 * e),
                    (cx + 1.3 * e, base - 1.6 * e),
                    (cx - 1.3 * e, base - 1.6 * e),
                ),
                encre,
            )
            ligne(cx, base - 5.6 * e, cx - s * 2.2 * e, base - 6.4 * e, encre, 0.45 * e)
            ligne(
                cx - s * 2.2 * e,
                base - 8.6 * e,
                cx - s * 2.2 * e,
                base - 1.4 * e,
                encre,
                0.3 * e,
            )
            for k in (1.0, 8.9):
                ligne(
                    axe + s * demi * 0.82,
                    base - k * e,
                    axe + s * porte * 1.7,
                    base - k * e,
                    encre,
                    0.2,
                )
        h_porte = hauteur * 0.68
        remplir(
            rect(axe - porte, base - hauteur * 0.86, 2 * porte, hauteur * 0.86),
            "#E9A870",
        )
        remplir(
            rect(axe - porte * 0.7, base - h_porte, porte * 1.4, h_porte), "#3D2028"
        )
        remplir(
            rect(axe - porte * 1.25, base - h_porte - 0.9, porte * 2.5, 0.9), "#FFE0B0"
        )
        ovale(axe, base - h_porte - 0.45, 0.4, 0.4, "#C4472F")
        remplir(rect(axe - demi - 0.6, base, largeur + 1.2, 0.8), "#C98355")

    def crete_1(x):
        return 67.0 + 1.2 * math.sin(x / 11.0)

    def crete_2(x):
        return 76.0 + 1.6 * math.sin((x + 30) / 14.0)

    def crete_3(x):
        return (
            89.0
            - 3.4 * math.exp(-(((x - 74) / 24) ** 2))
            + 2.6 * math.exp(-(((x - 30) / 20) ** 2))
        )

    def necropole():
        # Rangée lointaine, dont le pied disparaît derrière la première dune.
        for i, (x, a, h, coupe) in enumerate(
            (
                (1, 6.0, 11, 0.7),
                (27, 6.5, 14, 1.0),
                (59, 5.5, 10, 0.75),
                (66, 7.0, 15, 1.0),
                (91, 6.0, 12, 1.0),
            )
        ):
            pyramide(x, 69.0, a, h, 2240 + i, coupe, lointaine=True)
        dune(crete_1, ("#EDAD6C", "#D88E55", "#B86E46"), 2232, 70)

        pyramide(8, 77.0, 12.0, 24, 2250, 1.0, chapelle=True)
        pyramide(58, 76.0, 11.0, 23, 2251, 0.72, chapelle=True)
        pyramide(84, 77.0, 9.0, 18, 2252, 1.0)
        dune(crete_2, ("#F2B670", "#DC9255", "#B46A44"), 2233, 90)

        pyramide(71, 84.0, 13.0, 27, 2253, 0.86, chapelle=True)
        pyramide(28, 85.0, 21.0, 39, 2254, 1.0, chapelle=True)

    # 1.5 -- Premier plan ------------------------------------------------------

    def dromadaire(x, e, selle):
        """Dromadaire de profil, marchant vers la gauche, pieds sur la crête."""
        painter.save()
        painter.translate(x, crete_3(x) + 2.6)
        painter.scale(e, e)
        robe, ombre = "#6E3E2C", "#4A2628"
        ovale(0.6, 0.0, 5.2, 0.55, rgba("#5A2A24", 110))
        for hanche, genou, pied, couleur in (
            (-2.2, -3.4, -2.3, ombre),
            (2.4, 3.9, 3.6, ombre),
            (-1.6, -1.0, -0.9, robe),
            (3.0, 2.6, 2.2, robe),
        ):
            ligne(hanche, -5.2, genou, -2.7, couleur, 0.72)
            ligne(genou, -2.7, pied, -0.25, couleur, 0.48)
            ovale(genou, -2.7, 0.42, 0.42, couleur)
            ovale(pied - 0.15, -0.2, 0.55, 0.28, couleur)
        remplir(
            courbe(
                (-3.3, -5.4),
                (-3.2, -7.4, -1.8, -7.1, -1.2, -7.6),
                (-0.2, -10.3, 1.6, -10.0, 2.4, -7.7),
                (4.2, -7.5, 4.6, -5.8, 3.5, -4.7),
                (1.0, -4.0, -2.2, -4.1, -3.3, -5.4),
            ),
            robe,
        )
        arc(-2.6, -6.0, -5.2, -5.2, -5.2, -9.4, robe, 1.35)
        remplir(
            courbe(
                (-4.7, -9.0),
                (-5.0, -10.4, -5.9, -10.4, -7.3, -9.4),
                (-7.5, -8.7, -6.9, -8.5, -6.0, -8.8),
                (-5.5, -8.8, -5.0, -8.8, -4.7, -9.0),
            ),
            robe,
        )
        ligne(-5.0, -10.0, -4.7, -10.8, ombre, 0.35)
        ovale(-5.9, -9.6, 0.18, 0.18, "#140A0C")
        arc(3.9, -6.6, 5.1, -5.8, 4.8, -4.0, ombre, 0.4)
        remplir(poly((-1.0, -8.2), (1.9, -8.6), (2.7, -5.9), (-1.7, -5.5)), selle)
        ligne(-1.4, -6.1, 2.5, -6.5, "#F6CB5A", 0.3)
        for k in range(6):
            ligne(
                -1.5 + k * 0.8,
                -5.5 - k * 0.08,
                -1.5 + k * 0.8,
                -4.7 - k * 0.08,
                "#F6CB5A",
                0.16,
            )
        painter.restore()

    def guide(x):
        """Guide en jalabiya blanche et turban, tenant la longe."""
        sol = crete_3(x) + 2.8
        ovale(x + 0.3, sol, 2.4, 0.45, rgba("#5A2A24", 110))
        for dx in (-0.8, 0.7):
            ligne(x + dx * 0.6, sol - 2.0, x + dx, sol - 0.2, "#5A3428", 0.6)
        remplir(
            poly(
                (x - 1.0, sol - 9.0),
                (x + 1.0, sol - 9.0),
                (x + 1.9, sol - 1.4),
                (x - 1.9, sol - 1.4),
            ),
            degrade(sol - 9, sol - 1.4, "#FFFDF6", "#D9D2C6"),
        )
        ligne(x - 0.2, sol - 8.4, x - 0.4, sol - 1.8, "#BDB4A8", 0.22)
        ligne(x + 0.8, sol - 8.2, x + 2.4, sol - 6.4, "#F1ECE2", 0.8)
        ligne(x - 0.9, sol - 8.2, x - 1.8, sol - 5.0, "#F1ECE2", 0.8)
        ovale(x, sol - 9.9, 0.85, 0.95, "#6B3F2C")
        ovale(x + 0.1, sol - 10.7, 1.15, 0.7, "#FFFDF6")

    def caravane():
        def point(x, e, dx, dy):
            """Coordonnées d'un point local d'un dromadaire."""
            return x + dx * e, crete_3(x) + 2.6 + dy * e

        x1, x2 = 66.0, 80.0
        guide(52.0)
        dromadaire(x1, 1.3, "#B5352F")
        dromadaire(x2, 1.15, "#2F5E8C")
        # Longes : main du guide → premier museau, puis selle → second museau.
        main = (54.4, crete_3(52.0) + 2.8 - 6.4)
        for depart, arrivee in (
            (main, point(x1, 1.3, -6.8, -8.9)),
            (point(x1, 1.3, 2.5, -6.3), point(x2, 1.15, -6.8, -8.9)),
        ):
            milieu_x = (depart[0] + arrivee[0]) / 2
            milieu_y = max(depart[1], arrivee[1]) + 2.2
            arc(*depart, milieu_x, milieu_y, *arrivee, "#2E1A1C", 0.2)

    def empreintes():
        for k in range(11):
            x = 49.5 - k * 2.3
            y = crete_3(x) + 3.4 + k * 0.55 + (0.45 if k % 2 else -0.45)
            ovale(x, y, 0.4 + k * 0.035, 0.22 + k * 0.015, rgba("#7A3A28", 170))

    def acacia():
        x, pied = 95.0, 98.0
        ovale(x - 2, pied + 0.2, 8, 0.9, rgba("#5A2A24", 120))
        arc(x, pied, x - 2.2, pied - 6, x + 0.6, pied - 11, "#43231F", 1.5)
        for dx, dy in ((-7, -13.5), (-2, -15), (4, -14)):
            arc(
                x + 0.2,
                pied - 9,
                x + dx * 0.3,
                pied - 11.5,
                x + dx,
                pied + dy,
                "#43231F",
                0.65,
            )
        alea = random.Random(2234)
        for dx, dy, rx in ((-6.0, -14.2, 6.0), (4.5, -14.8, 5.5), (-1.0, -16.6, 7.0)):
            ovale(x + dx, pied + dy, rx, 1.6, "#3E4A2C")
            for _ in range(int(55 * densite) + 8):
                an, d = alea.uniform(0, math.tau), math.sqrt(alea.random())
                ovale(
                    x + dx + math.cos(an) * rx * d,
                    pied + dy + math.sin(an) * 1.8 * d,
                    0.5,
                    0.28,
                    alea.choice(("#2F3D26", "#56632F", "#8D8740")),
                )

    def bloc_sculpte(x, y, largeur, hauteur, angle):
        painter.save()
        painter.translate(x, y)
        painter.rotate(angle)
        ovale(1.0, 0.2, largeur * 0.65, 0.8, rgba("#5A2A24", 120))
        remplir(
            poly(
                (largeur / 2, 0),
                (largeur / 2 + 1.8, -1.2),
                (largeur / 2 + 1.8, -hauteur - 1.2),
                (largeur / 2, -hauteur),
            ),
            "#8E5038",
        )
        remplir(
            poly(
                (-largeur / 2, -hauteur),
                (largeur / 2, -hauteur),
                (largeur / 2 + 1.8, -hauteur - 1.2),
                (-largeur / 2 + 1.8, -hauteur - 1.2),
            ),
            "#FFD29C",
        )
        remplir(
            rect(-largeur / 2, -hauteur, largeur, hauteur),
            degrade(-hauteur, 0, "#EDAE74", "#C27A4E"),
        )
        trait(
            rect(-largeur / 2 + 0.6, -hauteur + 0.6, largeur - 1.2, hauteur - 1.2),
            "#8A4630",
            0.22,
        )
        # Signes gravés : croix ansée, œil et vaguelettes d'eau.
        cy, pas = -hauteur / 2, largeur / 3.4
        trait_c = "#7A3A28"
        painter.translate(0, cy)
        painter.scale(min(1.0, largeur / 14), min(1.0, largeur / 14))
        painter.translate(0, -cy)
        ovale(-pas, cy - 1.3, 0.7, 0.9, trait_c)
        ovale(-pas, cy - 1.3, 0.3, 0.5, "#DD9A64")
        ligne(-pas, cy - 0.5, -pas, cy + 1.7, trait_c, 0.35)
        ligne(-pas - 0.8, cy + 0.1, -pas + 0.8, cy + 0.1, trait_c, 0.35)
        arc(-1.3, cy - 0.4, 0, cy - 1.8, 1.3, cy - 0.4, trait_c, 0.3)
        arc(-1.3, cy - 0.4, 0, cy + 0.6, 1.3, cy - 0.4, trait_c, 0.3)
        ovale(0, cy - 0.5, 0.35, 0.35, trait_c)
        ligne(0, cy + 0.4, -0.4, cy + 1.6, trait_c, 0.28)
        for k in range(3):
            yy = cy - 1.0 + k * 1.1
            vague = QPainterPath(QPointF(pas - 1.2, yy))
            for j in range(1, 7):
                vague.lineTo(pas - 1.2 + j * 0.4, yy - (0.45 if j % 2 else 0))
            trait(vague, trait_c, 0.25)
        painter.restore()

    # 1.6 -- Drapeau soudanais -------------------------------------------------

    def drapeau():
        painter.save()
        painter.translate(4, 4)
        ombre = QPainterPath()
        ombre.addRoundedRect(QRectF(0.8, 1.0, 22.5, 15.4), 1.45, 1.45)
        remplir(ombre, rgba("#10243F", 115))
        fond = QPainterPath()
        fond.addRoundedRect(QRectF(0, 0, 22.5, 15.4), 1.35, 1.35)
        painter.save()
        painter.setClipPath(fond, Qt.ClipOperation.IntersectClip)
        for i, couleur in enumerate(("#D21034", "#FFFFFF", "#000000")):
            painter.fillRect(
                QRectF(0, i * 15.4 / 3, 22.5, 15.4 / 3 + 0.05), QColor(couleur)
            )
        # Triangle vert : sa pointe atteint le tiers de la longueur.
        remplir(poly((0, 0), (22.5 / 3, 15.4 / 2), (0, 15.4)), "#007229")
        painter.restore()
        trait(fond, "#F7F0E3", 0.8)
        trait(fond, "#BDA77F", 0.25)
        ligne(1.2, 15.9, 21.3, 15.9, "#D1B77F", 0.42)
        painter.restore()

    # 1.7 -- Composition générale ----------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        lointain()
        necropole()
        dune(crete_3, ("#F7BE76", "#D88A4E", "#9C5238"), 2235, 130)
        empreintes()
        caravane()
        acacia()
        bloc_sculpte(12, 98.5, 14, 6.5, -5)
        bloc_sculpte(26, 100, 8, 4.0, 9)
        drapeau()
    finally:
        painter.restore()
