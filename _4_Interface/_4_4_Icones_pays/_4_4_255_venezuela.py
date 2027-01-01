################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.255 – Venezuela                                                          #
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


def draw_venezuela_icon(
    painter: QPainter,
    centre: QPointF,
    taille: float,
):
    """Salto Ángel, Auyán-tepui et lagune de Canaima (zone 100 x 100).

    Géométrie commune :
    - ligne d'eau du fond à y = 60 : le massif s'y reflète par symétrie ;
    - soleil en haut à droite : faces droites claires, ombres vers la gauche ;
    - chaque objet posé sur la lagune est redessiné inversé sous sa ligne d'eau.
    """

    EAU = 60.0
    blanc = "#FFFBF2"
    noir = "#17161A"

    # Graine fixe : falaises, jungle et ridules identiques à chaque dessin.
    alea = random.Random(255)

    def forme(depart, *segments):
        """Contour fermé : (x, y) = droite, (cx, cy, x, y) = courbe quadratique."""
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

    def degrade(p1, p2, *couleurs):
        g = QLinearGradient(QPointF(*p1), QPointF(*p2))
        for i, couleur in enumerate(couleurs):
            g.setColorAt(i / (len(couleurs) - 1), QColor(couleur))
        return g

    def remplir(path, couleur):
        brosse = QColor(couleur) if isinstance(couleur, str) else couleur
        painter.setPen(Qt.PenStyle.NoPen)
        painter.fillPath(path, brosse)

    def stylo(couleur, epaisseur):
        pen = QPen(QColor(couleur), epaisseur)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        return pen

    def tracer(path, couleur, epaisseur):
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(stylo(couleur, epaisseur))
        painter.drawPath(path)
        painter.setPen(Qt.PenStyle.NoPen)

    def trait(p1, p2, couleur, epaisseur):
        painter.setPen(stylo(couleur, epaisseur))
        painter.drawLine(QPointF(*p1), QPointF(*p2))
        painter.setPen(Qt.PenStyle.NoPen)

    def courbe(p1, controle, p2, couleur, epaisseur):
        path = QPainterPath(QPointF(*p1))
        path.quadTo(*controle, *p2)
        tracer(path, couleur, epaisseur)

    def ligne(points, couleur, epaisseur):
        path = QPainterPath(QPointF(*points[0]))
        for p in points[1:]:
            path.lineTo(*p)
        tracer(path, couleur, epaisseur)

    def disque(x, y, rx, ry, couleur, contour=None, epaisseur=0.2):
        painter.setBrush(QColor(couleur))
        if contour is None:
            painter.setPen(Qt.PenStyle.NoPen)
        else:
            painter.setPen(stylo(contour, epaisseur))
        painter.drawEllipse(QPointF(x, y), rx, ry)
        painter.setPen(Qt.PenStyle.NoPen)

    def vapeur(x, y, rx, ry, opacite, couleur="#FFFFFF"):
        """Bouffée douce, sans contour, pour les nuages et l'embrun."""
        painter.save()
        painter.translate(x, y)
        painter.scale(rx, ry)
        g = QRadialGradient(QPointF(0, 0), 1.0)
        c0, c1, c2 = QColor(couleur), QColor(couleur), QColor(couleur)
        c0.setAlpha(opacite)
        c1.setAlpha(int(opacite * 0.7))
        c2.setAlpha(0)
        g.setColorAt(0.0, c0)
        g.setColorAt(0.55, c1)
        g.setColorAt(1.0, c2)
        painter.setBrush(g)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(QPointF(0, 0), 1.0, 1.0)
        painter.restore()

    def interpoler(table, x):
        for (x0, y0), (x1, y1) in zip(table, table[1:]):
            if x0 <= x <= x1:
                return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
        return table[0][1] if x < table[0][0] else table[-1][1]

    # 1.1 -- Géologie de l'Auyán-tepui (calculée une seule fois) ---------------

    arete = [
        (20, 24),
        (24, 17),
        (31, 13.5),
        (40, 11.5),
        (47, 12),
        (51, 13.5),
        (53.5, 15.2),
        (56, 12),
        (63, 9),
        (74, 8.5),
        (80, 11),
        (87, 12.5),
        (93, 20),
        (96, 27),
    ]
    pied = [(20, 43), (34, 41), (45, 44), (53, 49), (61, 43), (76, 40), (96, 45)]

    piliers = []
    x = 20.0
    while x < 95.5:
        large = alea.uniform(1.5, 4.4)
        droite = min(96.0, x + large)
        retrait = alea.choice((0.0, 0.0, 0.0, 1.2, 2.8, 5.0))
        piliers.append(
            (
                x,
                droite,
                interpoler(arete, x) + alea.uniform(-0.6, 0.8) + retrait,
                interpoler(arete, droite) + alea.uniform(-0.6, 0.8) + retrait,
                alea.choice(
                    ("#C48A72", "#B57866", "#D29C7E", "#A46B62", "#BE826C", "#CC9275")
                ),
            )
        )
        x = droite

    fissures = []
    for _ in range(85):
        x = alea.uniform(21, 95)
        y = interpoler(arete, x) + alea.uniform(0.5, 16)
        points = [(x, y)]
        for _ in range(alea.randint(3, 8)):
            x += alea.uniform(-0.55, 0.55)
            y += alea.uniform(1.0, 2.6)
            points.append((x, y))
        fissures.append((points, alea.uniform(0.12, 0.42)))

    coulures = [
        (
            alea.uniform(22, 94),
            alea.uniform(0.3, 1.5),
            alea.uniform(6, 22),
            alea.randint(35, 95),
        )
        for _ in range(38)
    ]
    vires = [
        (
            alea.uniform(21, 93),
            alea.choice((21.0, 28.5, 36.0)) + alea.uniform(-3.2, 3.2),
            alea.uniform(1.0, 5.5),
            alea.uniform(-0.8, 0.8),
        )
        for _ in range(46)
    ]
    maquis = [
        (x * 1.25 + 20 + alea.uniform(-0.4, 0.4), alea.uniform(0.45, 1.15))
        for x in range(61)
    ]

    arbres = []
    for rang in range(11):
        y = 42.0 + rang * 1.75
        rayon = 1.0 + rang * 0.14
        x = -1.0 + alea.uniform(0, 1.5)
        while x < 101:
            arbres.append(
                (
                    x,
                    y + alea.uniform(-0.9, 0.9),
                    rayon * alea.uniform(0.75, 1.3),
                    rang,
                    alea.random() < 0.035,
                )
            )
            x += rayon * 1.35

    def massif():
        """Falaises de grès en piliers, vires boisées et coulures sombres."""
        contour = poly(
            [(12, EAU), (18.5, 40)]
            + [(x, y) for x, y in arete]
            + [(98.5, 42), (103, EAU)]
        )
        remplir(contour, degrade((0, 10), (0, 58), "#C08872", "#8E6468", "#5E5A66"))

        painter.save()
        painter.setClipPath(contour, Qt.ClipOperation.IntersectClip)
        for gauche, droite, y_g, y_d, couleur in piliers:
            large = droite - gauche
            face = poly(
                [(gauche, y_g), (droite, y_d), (droite + 0.5, 55), (gauche - 0.5, 55)]
            )
            remplir(
                face,
                degrade(
                    (0, 8),
                    (0, 50),
                    QColor(couleur).lighter(112).name(),
                    couleur,
                    "#7D5A62",
                ),
            )
            # Arrondi du pilier : creux à gauche, arête ensoleillée à droite.
            remplir(
                poly(
                    [
                        (gauche, y_g),
                        (gauche + large * 0.38, y_g),
                        (gauche + large * 0.22, 55),
                        (gauche - 0.5, 55),
                    ]
                ),
                QColor(62, 34, 58, 105),
            )
            remplir(
                poly(
                    [
                        (droite - large * 0.24, y_d),
                        (droite, y_d),
                        (droite + 0.5, 55),
                        (droite - large * 0.12, 55),
                    ]
                ),
                QColor(255, 214, 160, 115),
            )
            trait((gauche, y_g), (gauche - 0.4, 52), QColor(52, 28, 48, 150), 0.22)

        # Grand renfoncement du canyon, d'où jaillit la chute.
        vapeur(52.0, 32.0, 9.5, 27.0, 165, "#332044")
        vapeur(28.0, 36.0, 6.0, 16.0, 110, "#332044")
        vapeur(88.0, 26.0, 7.0, 22.0, 80, "#FFD9A0")

        for x, large, long, alpha in coulures:
            y = interpoler(arete, x) + 0.8
            remplir(
                poly([(x - large / 2, y), (x + large / 2, y), (x + 0.1, y + long)]),
                QColor(48, 28, 40, alpha),
            )
        for points, epaisseur in fissures:
            ligne(points, QColor(55, 28, 42, 165), epaisseur)
            ligne(
                [(x + epaisseur, y) for x, y in points],
                QColor(255, 222, 186, 100),
                epaisseur * 0.5,
            )

        # Strates et vires végétalisées.
        for x, y, long, pente in vires:
            trait(
                (x, y + 0.5), (x + long, y + 0.5 + pente), QColor(48, 26, 40, 150), 0.45
            )
            trait((x, y), (x + long, y + pente), QColor(244, 206, 172, 170), 0.28)
            for i in range(int(long)):
                disque(
                    x + i + 0.4,
                    y - 0.2 + pente * i / long,
                    0.55,
                    0.35,
                    "#4F6B4A" if i % 2 else "#66825A",
                )
        painter.restore()

        # Maquis du sommet.
        for x, r in maquis:
            if 52.0 < x < 55.0 or x > 96:
                continue
            y = interpoler(arete, x) + 0.3
            disque(x, y, r, r * 0.65, "#365A44")
            disque(x + r * 0.3, y - r * 0.25, r * 0.55, r * 0.35, "#7A9A54")

    def chute():
        """Salto Ángel : filet qui s'élargit en voile, puis cascades."""

        def x_axe(y):
            return 53.5 + 0.35 * math.sin(y * 0.45)

        ys = [15.0 + i * 1.5 for i in range(22)]
        for ampleur, alpha in ((2.3, 45), (1.45, 95), (0.75, 245)):
            gauche = [(x_axe(y) - ampleur * (0.22 + (y - 15) / 24), y) for y in ys]
            droite = [(x_axe(y) + ampleur * (0.22 + (y - 15) / 28), y) for y in ys]
            remplir(poly(gauche + droite[::-1]), QColor(244, 250, 255, alpha))
        # Filets d'eau et panaches qui se détachent.
        for i in range(17):
            y = 18.0 + i * 1.55
            ecart = (y - 15) / 22
            for s in (-1, 1):
                courbe(
                    (x_axe(y), y),
                    (x_axe(y) + s * ecart * 1.4, y + 1.2),
                    (x_axe(y) + s * ecart * (1.8 + (i % 3) * 0.5), y + 4.2),
                    QColor(255, 255, 255, 150),
                    0.22,
                )
        trait((53.5, 13.6), (x_axe(17), 17), blanc, 0.75)

    def cascades_basses():
        """Rapides sinueux au pied de la chute, parmi les rochers."""
        for (p0, c1, c2, p1), large in (
            (((53.0, 46.0), (47.0, 49.0), (56.0, 53.0), (49.5, 60.0)), 1.5),
            (((54.5, 46.5), (60.0, 50.0), (53.0, 54.0), (57.5, 60.0)), 0.8),
        ):
            path = QPainterPath(QPointF(*p0))
            path.cubicTo(*c1, *c2, *p1)
            tracer(path, QColor(220, 238, 248, 85), large * 2.3)
            tracer(path, QColor(236, 248, 255, 190), large)
            tracer(path, "#FFFFFF", large * 0.3)
            for i in range(1, 6):
                p = path.pointAtPercent(i / 6)
                disque(
                    p.x() + (-1) ** i * large,
                    p.y() + 0.3,
                    large * 0.55,
                    large * 0.4,
                    "#4A4650",
                )
                vapeur(p.x(), p.y(), 1.2 + large, 0.9, 170)

    def jungle(rang_min, rang_max):
        for x, y, r, rang, fleuri in arbres:
            if not rang_min <= rang <= rang_max:
                continue
            t = rang / 10
            couleur = QColor(int(93 - 66 * t), int(124 - 50 * t), int(128 - 80 * t))
            if fleuri:
                couleur = QColor("#D9A928")
            disque(x, y, r, r * 0.95, couleur)
            disque(x + r * 0.28, y - r * 0.33, r * 0.62, r * 0.5, couleur.lighter(128))
            disque(x + r * 0.45, y - r * 0.55, r * 0.26, r * 0.2, couleur.lighter(165))
            # Touches irrégulières qui découpent le contour de la canopée.
            if 48.0 < x < 60.0 and rang > 6:
                continue
            for i in range(7):
                a = math.radians(188 + i * 27 + (x * 37) % 19)
                d = r * (0.92 + 0.22 * math.sin(x * 3.1 + i * 2.3))
                disque(
                    x + d * math.cos(a),
                    y + d * math.sin(a),
                    r * 0.24,
                    r * 0.17,
                    couleur.lighter(105 + (i % 3) * 14),
                )

    def paysage():
        """Lointains, tepui, chute et forêt : redessinés tels quels en reflet."""
        # Tepuis lointains, pâlis par la distance.
        remplir(
            forme(
                (-1, 58),
                (-1, 33),
                (3, 28.5),
                (13, 28),
                (16, 30.5),
                (17.5, 40),
                (24, 58),
            ),
            "#8FA3C4",
        )
        for x in (1.5, 4.5, 8.0, 11.0, 14.0):
            trait((x, 30), (x - 0.4, 42), QColor(70, 88, 130, 110), 0.55)
            trait((x + 0.9, 30), (x + 0.6, 40), QColor(235, 226, 232, 140), 0.35)
        remplir(forme((88, 58), (93, 36), (95, 33.5), (101, 34), (101, 58)), "#9AA7C6")
        massif()
        jungle(0, 3)
        chute()
        vapeur(53.5, 45.5, 11.0, 4.5, 235)
        vapeur(48.0, 47.0, 8.0, 3.0, 165)
        vapeur(60.0, 46.0, 7.0, 3.0, 145)
        jungle(4, 6)
        cascades_basses()
        jungle(7, 10)
        # Nuages accrochés au sommet.
        for x, y, rx, ry, a in (
            (24, 18, 9, 3.4, 235),
            (31, 20, 7, 2.4, 190),
            (18, 22, 8, 2.8, 175),
            (86, 12, 10, 3.4, 225),
            (94, 16, 8, 3.0, 205),
            (70, 30, 10, 1.7, 115),
            (37, 33, 9, 1.5, 105),
        ):
            vapeur(x, y, rx, ry, a)

    # 1.2 -- Lagune de Canaima -------------------------------------------------

    def sauts_de_lagune():
        """Rideaux d'eau couleur thé des petites chutes de la lagune."""
        remplir(
            forme((-1, 55.0), (14, 53.8, 29, 56.0), (32, 60.5), (-1, 61.0)), "#54342F"
        )
        for x, large, haut in (
            (1.0, 5.5, 55.4),
            (8.2, 4.2, 55.0),
            (14.4, 6.0, 54.9),
            (22.2, 4.6, 55.8),
        ):
            rideau = poly(
                [
                    (x, haut),
                    (x + large, haut + 0.3),
                    (x + large + 0.5, 60.5),
                    (x - 0.5, 60.5),
                ]
            )
            remplir(
                rideau, degrade((0, haut), (0, 60.5), "#A8552A", "#E49B55", "#FFF1DC")
            )
            for i in range(int(large * 2)):
                trait(
                    (x + i * 0.5 + 0.2, haut + 0.3),
                    (x + i * 0.5, 60.0),
                    QColor(255, 240, 214, 150 if i % 2 else 80),
                    0.18,
                )
            trait((x, haut), (x + large, haut + 0.3), "#FFE9C8", 0.45)
        for x in range(0, 30, 3):
            vapeur(x + 1.0, 60.4, 2.8, 1.1, 215)

    def moriche(x, y, h, penche, miroir=1):
        """Palmier moriche, aux feuilles en éventail, les pieds dans l'eau."""
        painter.save()
        painter.translate(x, y)
        painter.scale(1, miroir)
        tx, ty = penche, -h
        courbe((0, 0), (penche * 0.1, -h * 0.55), (tx, ty), "#4A342A", h * 0.075)
        courbe(
            (h * 0.012, 0),
            (penche * 0.1 + h * 0.012, -h * 0.55),
            (tx + h * 0.012, ty),
            "#B08562",
            h * 0.025,
        )
        for i, angle in enumerate((165, 200, -140, -100, -65, -30, 10, 40, 120)):
            a = math.radians(angle)
            cx = tx + h * 0.17 * math.cos(a)
            cy = ty + h * 0.15 * math.sin(a)
            trait((tx, ty), (cx, cy), "#6E7C38", h * 0.018)
            couleur = ("#2F6B3E", "#4A8A46", "#6FA352")[i % 3]
            for k in range(-6, 7):
                b = a + k * 0.19
                long = h * (0.19 - abs(k) * 0.007)
                ex, ey = cx + long * math.cos(b), cy + long * math.sin(b)
                courbe(
                    (cx, cy),
                    ((cx + ex) / 2, (cy + ey) / 2 - h * 0.01),
                    (ex, ey + h * 0.035),
                    couleur,
                    h * 0.016,
                )
        # Régimes de fruits brun-rouge.
        for dx in (-0.03, 0.035):
            for j in range(4):
                disque(
                    tx + dx * h + (j % 2) * h * 0.02,
                    ty + h * (0.06 + j * 0.028),
                    h * 0.021,
                    h * 0.021,
                    "#A4492C",
                )
        painter.restore()

    moriches = (
        (64.0, 64.5, 13.0, -1.6),
        (88.0, 66.0, 19.0, 1.8),
        (94.5, 72.0, 29.0, -2.6),
        (73.0, 62.6, 9.0, 1.0),
    )

    def drapeau(x, y):
        """Drapeau : jaune, bleu, rouge et arc de huit étoiles."""
        trait((x, y), (x, y - 10.5), "#5A3A26", 0.45)
        for i, couleur in enumerate(("#FFCC00", "#00247D", "#CF142B")):
            haut = y - 10.5 + i * 2.2
            remplir(
                forme(
                    (x, haut),
                    (x + 2.6, haut - 0.9, x + 5.2, haut),
                    (x + 7.8, haut + 0.9, x + 10.2, haut),
                    (x + 10.2, haut + 2.25),
                    (x + 7.8, haut + 3.15, x + 5.2, haut + 2.25),
                    (x + 2.6, haut + 1.35, x, haut + 2.25),
                ),
                couleur,
            )
        for i in range(8):
            a = math.radians(200 + i * 20)
            disque(
                x + 5.1 + 2.7 * math.cos(a),
                y - 5.5 + 1.7 * math.sin(a),
                0.24,
                0.24,
                blanc,
            )

    def curiara(x, y, miroir=1):
        """Pirogue monoxyle menée à la pagaie."""
        painter.save()
        painter.translate(x, y)
        painter.scale(1, miroir)
        if miroir == 1:
            drapeau(13.0, -1.6)
        # Passager au chapeau de paille.
        remplir(
            forme((3.0, -1.5), (2.8, -6.8, 5.4, -7.0), (8.0, -6.8, 7.8, -1.5)),
            "#2E7A7A",
        )
        disque(5.4, -8.6, 1.7, 1.8, "#A8704A")
        remplir(
            forme((2.6, -9.6), (3.8, -11.8, 5.4, -11.8), (7.0, -11.8, 8.2, -9.6)),
            "#E7C984",
        )
        trait((2.2, -9.6), (8.6, -9.6), "#C9A45C", 0.6)
        # Piroguier, torse penché sur sa pagaie.
        remplir(
            forme((-8.2, -1.5), (-8.8, -7.4, -6.4, -8.4), (-3.8, -8.0, -4.0, -1.5)),
            "#C6402F",
        )
        disque(-6.6, -10.1, 1.7, 1.85, "#8E5538")
        disque(-6.2, -10.7, 1.75, 1.3, noir)
        trait((-12.6, 3.0), (-4.6, -9.6), "#C58C54", 0.7)
        remplir(
            forme((-12.2, 2.4), (-14.8, 4.0, -13.8, 6.0), (-11.4, 4.6, -12.2, 2.4)),
            "#C58C54",
        )
        courbe((-7.4, -6.8), (-9.6, -4.0), (-9.3, -2.2), "#8E5538", 1.1)
        courbe((-5.6, -6.8), (-4.2, -5.0), (-6.2, -7.0), "#8E5538", 1.1)
        coque = forme(
            (-19.0, -3.8),
            (-13.0, -1.2, -2.0, -1.4),
            (11.0, -1.2, 19.0, -4.4),
            (15.0, 1.6, 8.0, 2.0),
            (-7.0, 2.4, -12.0, 1.4),
            (-16.0, 0.0, -19.0, -3.8),
        )
        remplir(coque, degrade((0, -3), (0, 2.4), "#B9763F", "#7A4527", "#45261A"))
        courbe((-19.0, -3.8), (-9.0, -0.4), (0, -1.4), "#EAB878", 0.55)
        courbe((0, -1.4), (11.0, -1.0), (19.0, -4.4), "#EAB878", 0.55)
        courbe((-15.0, -0.4), (0, 1.4), (15.0, -0.8), "#5E321E", 0.3)
        painter.restore()

    # 1.3 -- Faune et flore ----------------------------------------------------

    def capybara(x, y, e, miroir=1):
        """Chigüire : museau carré, petites oreilles et poil rêche."""
        painter.save()
        painter.translate(x, y)
        painter.scale(e, e * miroir)
        brun, sombre, clair = "#9A6638", "#63401F", "#C99357"
        for px, c in ((-3.5, sombre), (9.0, sombre), (-6.0, brun), (6.0, brun)):
            remplir(
                poly(
                    [
                        (px - 1.5, -5.5),
                        (px + 1.5, -5.5),
                        (px + 1.0, -0.6),
                        (px - 1.0, -0.6),
                    ]
                ),
                c,
            )
            for dx in (-1.0, 0.0, 1.0):
                trait((px + dx - 0.3, -0.4), (px + dx - 0.7, 0.3), "#2E1D12", 0.7)
        corps = forme(
            (-9.0, -12.0),
            (-3.0, -16.4, 5.0, -15.4),
            (13.6, -14.4, 13.4, -8.6),
            (13.0, -3.4, 6.0, -3.6),
            (-4.0, -2.6, -8.0, -5.2),
            (-11.0, -8.0, -9.0, -12.0),
        )
        remplir(corps, degrade((6, -15), (-4, -3), clair, brun, sombre))
        painter.save()
        painter.setClipPath(corps, Qt.ClipOperation.IntersectClip)
        for i in range(110):
            px = -10 + (i * 7.3) % 24
            py = -16 + (i * 3.7) % 13
            trait(
                (px, py),
                (px + 1.3, py + 0.7),
                QColor(233, 184, 120, 150) if i % 3 else QColor(70, 42, 20, 160),
                0.22,
            )
        painter.restore()
        # Tête massive au museau tronqué.
        tete = forme(
            (-7.0, -14.0),
            (-9.6, -18.0, -14.0, -17.4),
            (-19.0, -16.4, -19.4, -13.6),
            (-20.0, -9.4, -17.6, -8.6),
            (-13.0, -7.2, -9.0, -6.4),
            (-5.6, -9.0, -7.0, -14.0),
        )
        remplir(tete, degrade((-12, -18), (-14, -7), clair, brun, sombre))
        remplir(
            forme(
                (-19.2, -14.4),
                (-19.8, -9.4, -17.4, -8.8),
                (-15.4, -10.0, -16.0, -14.0),
                (-17.4, -15.8, -19.2, -14.4),
            ),
            "#6E4A2C",
        )
        disque(-18.6, -13.6, 0.55, 0.45, noir)
        courbe((-19.2, -10.6), (-17.6, -9.8), (-15.8, -10.4), "#2E1D12", 0.35)
        disque(-13.4, -14.4, 0.85, 0.75, noir)
        disque(-13.1, -14.7, 0.25, 0.25, blanc)
        for dx in (-8.6, -11.0):
            disque(dx, -17.6, 1.25, 1.6, sombre)
            disque(dx, -17.4, 0.6, 0.9, "#C08A68")
        for dy in (-0.8, 0.2, 1.2):
            trait((-17.6, -10.6 + dy * 0.4), (-20.2, -10.6 + dy), "#D9BB95", 0.08)
        painter.restore()

    def tyran(x, y, e):
        """Petit tyran quiquivi perché sur le dos du chigüire."""
        painter.save()
        painter.translate(x, y)
        painter.scale(e, e)
        for dx in (-0.6, 0.8):
            trait((dx, -1.0), (dx, 0), noir, 0.3)
        remplir(poly([(1.6, -2.6), (5.4, -1.6), (1.4, -1.4)]), "#6E4E30")
        disque(0.2, -2.4, 2.3, 1.7, "#F6CF2F")
        remplir(
            forme((-0.4, -3.8), (2.4, -4.6, 3.6, -1.8), (1.0, -2.0, -0.4, -3.8)),
            "#7C5A36",
        )
        disque(-1.7, -4.0, 1.45, 1.35, noir)
        trait((-3.0, -4.5), (-0.6, -4.8), blanc, 0.55)
        remplir(poly([(-2.9, -4.1), (-4.8, -3.5), (-2.8, -3.3)]), noir)
        disque(-2.2, -4.0, 0.22, 0.22, blanc)
        painter.restore()

    def ara(x, y, e, sens=1, leve=1.0):
        """Ara rouge en vol, aux ailes jaunes et bleues."""
        painter.save()
        painter.translate(x, y)
        painter.scale(e * sens, e)
        # Aile éloignée, longue queue, corps puis aile proche.
        remplir(
            forme(
                (0.5, -0.8),
                (-1.0, -7.5 * leve, -6.0, -9.0 * leve),
                (-4.4, -4.0 * leve, -2.4, 0.2),
            ),
            "#7E1F2A",
        )
        remplir(
            forme((-3.6, -0.4), (-10.0, 0.0, -15.0, 2.8), (-9.0, 2.2, -3.4, 1.4)),
            "#D9302C",
        )
        trait((-6.0, 0.9), (-14.4, 2.7), "#2D62B8", 0.55)
        disque(0, 0.2, 4.4, 1.85, "#E23A2E")
        disque(4.2, -0.6, 2.0, 1.85, "#E23A2E")
        remplir(
            forme(
                (2.2, -0.6),
                (1.6, -8.0 * leve, -3.6, -11.6 * leve),
                (-2.6, -5.0 * leve, -2.4, 0.6),
            ),
            "#D9302C",
        )
        remplir(
            forme(
                (1.4, -2.6 * leve),
                (-0.4, -7.4 * leve, -3.6, -11.6 * leve),
                (-2.4, -6.0 * leve, -1.8, -2.6 * leve),
            ),
            "#F4C21F",
        )
        remplir(
            forme(
                (-0.6, -6.4 * leve),
                (-2.0, -9.4 * leve, -3.6, -11.6 * leve),
                (-2.8, -8.0 * leve, -2.2, -5.8 * leve),
            ),
            "#2457B5",
        )
        disque(5.0, -0.7, 1.15, 1.05, "#FFF2E6")
        disque(5.1, -0.9, 0.36, 0.36, noir)
        remplir(
            forme((5.7, -2.0), (8.4, -1.4, 7.2, 1.2), (6.6, -0.4, 5.6, -0.2)), "#EFE3CC"
        )
        remplir(forme((5.7, 0.2), (6.8, 0.2, 7.0, 1.2), (5.8, 1.4)), noir)
        painter.restore()

    fleurs = []
    for bx, by, n in (
        (3, 9, 16),
        (11, 6, 15),
        (20, 9, 12),
        (5, 20, 11),
        (13, 15, 10),
        (27, 14, 10),
        (1, 2, 12),
        (19, 2, 9),
    ):
        for _ in range(n):
            fleurs.append(
                (
                    bx + alea.uniform(-4.2, 4.2),
                    by + alea.uniform(-3.2, 3.2),
                    alea.uniform(0.75, 1.45),
                    alea.uniform(0, 6.28),
                )
            )

    def araguaney():
        """Branche d'araguaney, l'arbre national, couverte de fleurs d'or."""
        for p1, c, p2, ep in (
            ((-2, 10), (10, 18), (22, 22.5), 1.8),
            ((22, 22.5), (28, 23), (33, 18), 0.8),
            ((6, 14), (10, 7), (19, 5), 0.9),
            ((11, 17), (9, 24), (3, 27), 0.8),
            ((17, 20.5), (22, 15), (27, 13), 0.7),
        ):
            courbe(p1, c, p2, "#4E3526", ep)
            courbe(
                (p1[0], p1[1] - ep * 0.2),
                (c[0], c[1] - ep * 0.2),
                (p2[0], p2[1] - ep * 0.2),
                "#94704E",
                ep * 0.3,
            )
        for x, y, r, phase in fleurs:
            for i in range(5):
                a = phase + i * math.tau / 5
                disque(
                    x + r * 0.62 * math.cos(a),
                    y + r * 0.62 * math.sin(a),
                    r * 0.62,
                    r * 0.62,
                    "#FFD21A" if i % 2 else "#F9B90F",
                )
            disque(x + r * 0.15, y - r * 0.25, r * 0.55, r * 0.5, "#FFE45E")
            disque(x, y, r * 0.22, r * 0.22, "#C96A0C")

    def troupiale(x, y):
        """Turpial, l'oiseau national : capuchon noir et manteau orangé."""
        painter.save()
        painter.translate(x, y)
        for dx in (-0.7, 1.1):
            trait((dx, -1.8), (dx + 0.2, 0.2), "#56606A", 0.45)
        remplir(poly([(1.8, -3.0), (8.4, 2.4), (7.0, 3.4), (0.6, -1.6)]), noir)
        remplir(
            forme(
                (-3.2, -6.0),
                (1.6, -8.4, 3.6, -3.4),
                (3.0, -0.8, -0.6, -1.4),
                (-4.0, -2.4, -3.2, -6.0),
            ),
            "#FF8A12",
        )
        remplir(
            forme((-1.0, -6.2), (3.8, -7.0, 5.6, -0.4), (1.6, -2.0, -1.0, -6.2)), noir
        )
        trait((0.6, -5.0), (4.2, -1.8), blanc, 0.8)
        disque(-3.0, -7.4, 2.25, 2.1, noir)
        remplir(
            forme((-3.6, -5.8), (-4.8, -2.8, -2.6, -3.6), (-1.4, -4.6, -0.8, -5.8)),
            noir,
        )
        disque(-3.5, -7.7, 0.95, 0.8, "#3FB6E8")
        disque(-3.6, -7.7, 0.45, 0.45, "#FFD83A")
        disque(-3.65, -7.7, 0.2, 0.2, noir)
        remplir(poly([(-4.8, -8.2), (-8.2, -6.6), (-4.7, -6.6)]), "#3D4A57")
        painter.restore()

    def orchidee(x, y, e, angle):
        """Cattleya mossiae, la fleur nationale."""
        painter.save()
        painter.translate(x, y)
        painter.rotate(angle)
        painter.scale(e, e)
        for a, long, large, c in (
            (-90, 7.6, 1.7, "#E3B7E6"),
            (35, 7.2, 1.7, "#D9A6DF"),
            (145, 7.2, 1.7, "#D9A6DF"),
            (-158, 7.4, 3.3, "#EBC4EC"),
            (-22, 7.4, 3.3, "#EBC4EC"),
        ):
            painter.save()
            painter.rotate(a)
            remplir(
                forme(
                    (0, 0),
                    (long * 0.35, -large * 1.35, long * 0.8, -large * 0.7),
                    (long * 1.08, 0, long * 0.8, large * 0.7),
                    (long * 0.35, large * 1.35, 0, 0),
                ),
                c,
            )
            courbe((0.6, 0), (long * 0.5, -0.3), (long * 0.88, 0), "#B677C2", 0.22)
            painter.restore()
        # Labelle frangé, à gorge jaune et veines pourpres.
        labelle = forme(
            (-1.3, 0.2),
            (-3.6, 2.2, -4.4, 4.6),
            (-4.6, 6.2, -3.0, 6.0),
            (-2.6, 7.6, -1.0, 6.9),
            (0.0, 8.4, 1.0, 6.9),
            (2.6, 7.6, 3.0, 6.0),
            (4.6, 6.2, 4.4, 4.6),
            (3.6, 2.2, 1.3, 0.2),
        )
        remplir(labelle, "#C24FA0")
        tracer(labelle, "#F4D6EC", 0.45)
        remplir(
            forme((-1.2, 0.4), (-2.4, 3.4, 0, 4.8), (2.4, 3.4, 1.2, 0.4)), "#FFC928"
        )
        for dx in (-1.6, -0.6, 0.5, 1.6):
            courbe((dx * 0.3, 2.6), (dx, 4.6), (dx * 1.5, 6.4), "#7D1F68", 0.22)
        courbe((0, -0.8), (0.5, 1.0), (0, 2.2), "#F7ECF5", 1.1)
        painter.restore()

    def feuille(x, y, longueur, largeur, angle, couleur):
        painter.save()
        painter.translate(x, y)
        painter.rotate(angle)
        remplir(
            forme(
                (0, 0),
                (longueur * 0.45, -largeur, longueur, 0),
                (longueur * 0.45, largeur, 0, 0),
            ),
            couleur,
        )
        courbe(
            (0, 0),
            (longueur * 0.5, -largeur * 0.1),
            (longueur * 0.93, 0),
            "#A6CF7E",
            0.3,
        )
        painter.restore()

    painter.save()

    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        # 1.3.1 -- Ciel du matin -----------------------------------------------
        painter.fillRect(
            QRectF(0, 0, 100, EAU),
            degrade((0, 0), (0, 48), "#2F78C4", "#7DB8E6", "#E9F0EA", "#FFE6C4"),
        )
        vapeur(99, 2, 34, 28, 170, "#FFF1BE")
        for x, y, rx, ry, a in (
            (44, 4.5, 13, 3.2, 220),
            (50, 3.0, 8, 3.0, 235),
            (68, 3.5, 10, 2.0, 150),
            (9, 34, 13, 2.4, 185),
            (38, 2.0, 7, 2.0, 180),
        ):
            vapeur(x, y, rx, ry, a)

        # 1.3.2 -- Auyán-tepui, Salto Ángel et forêt ---------------------------
        paysage()
        # Arc-en-ciel né dans l'embrun.
        for i, couleur in enumerate(
            ("#FF5A5A", "#FFA23C", "#FFE74A", "#6FD66A", "#4FB4F0", "#8A70E0")
        ):
            c = QColor(couleur)
            c.setAlpha(68)
            r = 17.0 - i * 0.75
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(stylo(c, 0.8))
            painter.drawArc(QRectF(52 - r, 52 - r, 2 * r, 2 * r), 25 * 16, 130 * 16)
            painter.setPen(Qt.PenStyle.NoPen)

        ara(13.0, 41.0, 0.72, 1, 1.0)
        ara(26.5, 36.0, 0.52, 1, 0.55)

        # 1.3.3 -- Lagune couleur thé et reflet du massif ----------------------
        lagune = QRectF(0, EAU, 100, 100 - EAU)
        painter.fillRect(
            lagune,
            degrade((0, EAU), (0, 100), "#B98E72", "#9A5A36", "#6D321F", "#3F1D17"),
        )
        painter.save()
        painter.setClipRect(lagune, Qt.ClipOperation.IntersectClip)
        painter.save()
        painter.setOpacity(0.55)
        painter.translate(0, 2 * EAU)
        painter.scale(1, -1)
        painter.fillRect(
            QRectF(0, 0, 100, 30), degrade((0, 0), (0, 30), "#2F78C4", "#9DCBEA")
        )
        paysage()
        painter.restore()
        # Voile ambré des tanins, plus dense près du spectateur.
        painter.fillRect(
            lagune,
            degrade(
                (0, EAU),
                (0, 100),
                QColor(150, 75, 35, 30).name(QColor.NameFormat.HexArgb),
                QColor(80, 32, 20, 140).name(QColor.NameFormat.HexArgb),
            ),
        )
        # Reflets des palmiers, de la pirogue et des chigüires.
        painter.save()
        painter.setOpacity(0.42)
        for x, y, h, penche in moriches:
            moriche(x, y, h, penche, -1)
        curiara(40.0, 74.0, -1)
        capybara(78.0, 91.0, 0.95, -1)
        painter.restore()
        for i in range(210):
            y = EAU + 0.8 + 40 * alea.random() ** 1.3
            x = alea.uniform(-3, 100)
            k = (y - EAU) / 40
            couleur = QColor(255, 224, 190, 105) if i % 3 else QColor(58, 22, 16, 120)
            trait(
                (x, y), (x + 0.8 + 6.0 * k * alea.random(), y), couleur, 0.12 + 0.36 * k
            )
        painter.restore()

        sauts_de_lagune()

        # 1.3.4 -- Moriches et pirogue -----------------------------------------
        for x, y, h, penche in sorted(moriches, key=lambda m: m[1]):
            disque(x, y + 0.3, h * 0.12, h * 0.025, "#4A2A1E")
            moriche(x, y, h, penche)
            for r in (h * 0.11, h * 0.2):
                courbe(
                    (x - r, y + 0.3),
                    (x, y + 0.3 + r * 0.35),
                    (x + r, y + 0.3),
                    "#FFE3C4",
                    0.25,
                )

        curiara(40.0, 74.0)
        # Sillage en V derrière la poupe et remous de la pagaie.
        for d in (1.0, 2.2, 3.4):
            courbe(
                (58, 75.4 + d * 0.3),
                (61 + d, 75.8 + d * 0.7),
                (63 + d * 2, 76.2 + d * 1.2),
                QColor(255, 225, 192, 120),
                0.22,
            )
        for r in (2.0, 3.8):
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(stylo("#FFE9D0", 0.3))
            painter.drawEllipse(QPointF(27.0, 78.0), r, r * 0.28)
            painter.setPen(Qt.PenStyle.NoPen)

        # 1.3.5 -- Berges de sable rosé ----------------------------------------
        for berge in (
            forme((-1, 84), (13, 83.0, 22, 90.0), (30, 96.0, 42, 101), (-1, 101)),
            forme((54, 101), (59, 92.0, 70, 90.8), (84, 88.4, 101, 85.0), (101, 101)),
        ):
            tracer(berge, "#FFE6D2", 1.1)
            remplir(berge, degrade((0, 85), (0, 100), "#F0C4AC", "#D49A84", "#A96E60"))
            painter.save()
            painter.setClipPath(berge, Qt.ClipOperation.IntersectClip)
            for _ in range(160):
                x, y = alea.uniform(0, 100), alea.uniform(83, 100)
                disque(
                    x,
                    y,
                    0.3,
                    0.2,
                    alea.choice(("#FFE4D2", "#B9735F", "#8E5A50", "#F7D0B4")),
                )
            painter.restore()

        # 1.3.6 -- Chigüires au bord de l'eau ----------------------------------
        disque(73.5, 92.2, 17.0, 2.0, QColor(90, 45, 35, 105))
        capybara(78.0, 91.6, 0.95)
        tyran(81.0, 76.8, 1.0)
        disque(90.0, 97.4, 9.0, 1.3, QColor(90, 45, 35, 105))
        capybara(92.0, 97.2, 0.48)
        for x, y in ((62, 93), (66, 96), (97, 91), (99, 99)):
            for dx in (-1.6, -0.6, 0.5, 1.5):
                courbe(
                    (x, y),
                    (x + dx * 0.4, y - 3.0),
                    (x + dx * 1.5, y - 4.6),
                    "#4F7A3C",
                    0.45,
                )

        # 1.3.7 -- Premier plan : orchidées, araguaney et turpial --------------
        for x, y, long, large, angle, couleur in (
            (7, 101, 20, 3.0, -112, "#2D6A3C"),
            (11, 101, 22, 3.2, -62, "#3E8246"),
            (9, 102, 24, 3.0, -28, "#2D6A3C"),
            (5, 101, 16, 2.8, -148, "#4C9150"),
        ):
            feuille(x, y, long, large, angle, couleur)
        courbe((10, 100), (9, 93), (9.5, 88), "#4C7A3A", 0.9)
        courbe((11, 100), (18, 96), (22.5, 94), "#4C7A3A", 0.8)
        orchidee(9.5, 87.5, 1.05, -8)
        orchidee(23.0, 93.5, 0.72, 16)
        araguaney()
        troupiale(24.0, 22.2)
        # Pétales d'araguaney tombés au vent.
        for x, y, a in ((31, 29, 30), (6, 33, -40), (35, 45, 65), (19, 52, 15)):
            painter.save()
            painter.translate(x, y)
            painter.rotate(a)
            disque(0, 0, 0.9, 0.45, "#FFD21A")
            painter.restore()

    finally:
        painter.restore()
