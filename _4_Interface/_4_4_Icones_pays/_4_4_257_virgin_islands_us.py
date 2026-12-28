################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.257 – Virgin Islands, US                                                 #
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


def draw_virgin_islands_us_icon(
    painter: QPainter,
    centre: QPointF,
    taille: float,
):
    """Mocko Jumbie, moulin à sucre et Trunk Cay, à St. John."""

    # Palette caribéenne : lagon turquoise, sable clair, pierre ocre des moulins
    # et couleurs franches des costumes de carnaval.
    vert = "#3F7D4E"
    vert_clair = "#64A05A"
    vert_sombre = "#285A3D"
    sable = "#F4E6C4"
    sable_ombre = "#DCC696"
    pierre = "#A8957A"
    pierre_sombre = "#6E5F4E"
    brique = "#B4573F"
    bois = "#6B4A32"
    rouge = "#D73B3E"
    jaune = "#FFC928"
    orange = "#F28A23"
    violet = "#70419A"
    bleu = "#1767A8"
    blanc = "#FFF9EC"
    noir = "#242830"

    # Graine fixe : l'appareillage de pierre est identique à chaque dessin.
    alea = random.Random(257)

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

    def disque(x, y, rx, ry, couleur, contour=None, epaisseur=0.25):
        painter.setBrush(QColor(couleur))
        if contour is None:
            painter.setPen(Qt.PenStyle.NoPen)
        else:
            painter.setPen(QPen(QColor(contour), epaisseur))
        painter.drawEllipse(QPointF(x, y), rx, ry)
        painter.setPen(Qt.PenStyle.NoPen)

    def feuille(x, y, longueur, largeur, angle, couleur):
        """Feuille pointue partant de (x, y), orientée selon angle (degrés)."""
        painter.save()
        painter.translate(x, y)
        painter.rotate(angle)
        remplir(
            forme(
                (0, 0),
                (longueur * 0.5, -largeur, longueur, 0),
                (longueur * 0.5, largeur, 0, 0),
            ),
            couleur,
        )
        trait((0, 0), (longueur * 0.85, 0), vert_sombre, 0.18)
        painter.restore()

    def nuage(x, y, echelle):
        for dx, dy, r in ((-4.2, 0.6, 2.4), (-1.2, -0.7, 3.3), (2.6, 0.1, 2.9)):
            disque(
                x + dx * echelle,
                y + dy * echelle,
                r * echelle,
                r * echelle * 0.68,
                QColor(255, 255, 255, 190),
            )
        disque(x, y + 1.5 * echelle, 7.2 * echelle, 1.3 * echelle, "#F3F8F7")

    def palmier(x_pied, y_pied, x_tete, y_tete, envergure):
        """Cocotier au stipe courbe et aux palmes retombantes."""
        courbe(
            (x_pied, y_pied),
            (x_pied - 0.4, (y_pied + y_tete) / 2),
            (x_tete, y_tete),
            bois,
            envergure * 0.13,
        )
        for dx, dy in (
            (-1.0, 0.25),
            (-0.8, -0.38),
            (-0.2, -0.65),
            (0.5, -0.55),
            (1.0, -0.08),
            (0.72, 0.5),
        ):
            bout = (x_tete + dx * envergure, y_tete + dy * envergure)
            mx = x_tete + dx * envergure * 0.55
            my = y_tete + dy * envergure * 0.55 - envergure * 0.35
            remplir(
                forme(
                    (x_tete, y_tete),
                    (mx, my, *bout),
                    (mx, my + envergure * 0.36, x_tete, y_tete),
                ),
                vert if dx < 0 else vert_sombre,
            )
        disque(x_tete - 0.5, y_tete + 0.6, 0.7, 0.7, "#8A6436")
        disque(x_tete + 0.7, y_tete + 0.5, 0.7, 0.7, "#75532D")

    def voilier(x, y, e=1.0):
        remplir(poly([(x, y - 7 * e), (x, y - 0.8 * e), (x - 3.6 * e, y - e)]), blanc)
        remplir(
            poly([(x + 0.5 * e, y - 5.8 * e), (x + 3.2 * e, y - e), (x + 0.5, y - e)]),
            "#E8EEF0",
        )
        trait((x + 0.2, y - 7.4 * e), (x + 0.2, y), bois, 0.3)
        remplir(
            forme(
                (x - 4 * e, y - 0.3),
                (x + 4 * e, y - 0.3),
                (x + 2.6 * e, y + 1.4 * e),
                (x - 2.8 * e, y + 1.4 * e),
            ),
            rouge,
        )
        trait((x - 5 * e, y + 2.4 * e), (x + 4 * e, y + 2.4 * e), "#BFE8E6", 0.28)

    def moulin_a_sucre():
        """Tour tronconique en ruine, inspirée du moulin d'Annaberg (St. John)."""
        # Ombre au sol.
        disque(20, 76.5, 17, 2.6, QColor(30, 55, 38, 90))

        tour = forme(
            (7.0, 76.0),
            (10.6, 39.5),
            (13.0, 38.2),
            (14.8, 39.8),
            (18.2, 37.6),
            (22.0, 39.0),
            (24.6, 37.9),
            (29.4, 39.6),
            (33.0, 76.0),
            (20.0, 78.2, 7.0, 76.0),
        )
        remplir(tour, pierre)

        # Appareillage irrégulier de pierres, briques et corail.
        painter.save()
        painter.setClipPath(tour, Qt.ClipOperation.IntersectClip)
        teintes = (
            "#C4AF8E",
            "#B29C7C",
            "#99866C",
            "#8A7963",
            "#CDBB9B",
            "#A9745A",
        )
        y = 37.0
        rang = 0
        while y < 79:
            x = 5.0 - (rang % 2) * 1.7
            while x < 35:
                w = alea.uniform(2.2, 4.3)
                h = alea.uniform(1.75, 2.35)
                painter.setBrush(QColor(alea.choice(teintes)))
                painter.setPen(QPen(QColor(pierre_sombre), 0.2))
                painter.drawRoundedRect(QRectF(x, y, w, h), 0.7, 0.7)
                x += w + 0.2
            y += 2.35
            rang += 1
        painter.setPen(Qt.PenStyle.NoPen)

        # Modelé cylindrique : lumière à gauche, ombre à droite.
        ombre = QLinearGradient(7, 0, 33, 0)
        ombre.setColorAt(0.0, QColor(60, 45, 35, 70))
        ombre.setColorAt(0.28, QColor(255, 235, 190, 45))
        ombre.setColorAt(0.62, QColor(60, 45, 35, 15))
        ombre.setColorAt(1.0, QColor(40, 30, 30, 140))
        painter.fillRect(QRectF(5, 36, 30, 44), ombre)
        painter.restore()

        tracer(tour, pierre_sombre, 0.55)

        # Grande porte voûtée et son arc de briques.
        remplir(
            forme(
                (14.0, 76.8),
                (14.0, 63.5),
                (14.4, 58.2, 19.5, 58.0),
                (24.6, 58.2, 25.0, 63.5),
                (25.0, 76.8),
            ),
            "#2E2723",
        )
        for i in range(11):
            a = math.pi + i * math.pi / 10
            trait(
                (19.5 + 5.7 * math.cos(a), 63.7 + 5.9 * math.sin(a)),
                (19.5 + 7.5 * math.cos(a), 63.7 + 7.7 * math.sin(a)),
                brique,
                1.45,
            )
        for y_jambage in range(65, 76, 2):
            trait((12.3, y_jambage), (13.7, y_jambage), brique, 1.25)
            trait((25.3, y_jambage), (26.7, y_jambage), brique, 1.25)

        # Petite baie haute.
        remplir(
            forme(
                (17.7, 51.0),
                (17.7, 46.5),
                (20.0, 43.6, 22.3, 46.5),
                (22.3, 51.0),
            ),
            "#2E2723",
        )
        courbe((17.0, 46.4), (20.0, 42.2), (23.0, 46.4), brique, 1.15)
        trait((16.8, 51.4), (23.2, 51.4), "#D3C3A2", 0.9)

        # Végétation qui colonise le sommet de la ruine.
        for x, y, angle in (
            (11.5, 39.0, 205),
            (12.0, 39.0, 255),
            (12.5, 39.5, 120),
            (25.5, 38.5, 290),
            (26.0, 38.8, 345),
            (27.0, 39.0, 60),
        ):
            feuille(x, y, 3.8, 1.5, angle, vert_clair)
        courbe((26.5, 39.0), (30.0, 45.0), (28.2, 52.0), vert, 0.35)
        for x, y in ((28.3, 42.5), (29.0, 46.2), (28.5, 50.0)):
            feuille(x, y, 2.0, 1.0, 25, vert)

    def jambe(hanche, genou, pied, couleur_a, couleur_b):
        """Long pantalon rayé masquant l'échasse, avec patin de bois."""
        path = QPainterPath(QPointF(*hanche))
        path.lineTo(*genou)
        path.lineTo(*pied)
        tracer(path, noir, 4.7)
        tracer(path, couleur_a, 3.9)

        # Rayures régulières, réparties sur toute la jambe (genou compris).
        painter.setPen(QPen(QColor(couleur_b), 1.55))
        for i in range(1, 12):
            t = i / 12
            point = path.pointAtPercent(t)
            angle = math.radians(path.angleAtPercent(t))
            nx, ny = math.sin(angle) * 1.9, math.cos(angle) * 1.9
            painter.drawLine(
                QPointF(point.x() - nx, point.y() - ny),
                QPointF(point.x() + nx, point.y() + ny),
            )
        painter.setPen(Qt.PenStyle.NoPen)

        # Revers, bout d'échasse et patin.
        xp, yp = pied
        trait((xp - 2.1, yp), (xp + 2.1, yp), jaune, 1.3)
        trait((xp, yp + 0.8), (xp, yp + 3.0), bois, 1.6)
        remplir(
            poly(
                [
                    (xp - 2.3, yp + 2.8),
                    (xp + 2.3, yp + 2.8),
                    (xp + 2.8, yp + 4.4),
                    (xp - 2.8, yp + 4.4),
                ]
            ),
            "#4A3022",
        )

    def mocko_jumbie():
        """Danseur sur échasses, figure emblématique des fêtes des îles Vierges."""
        # Ombres sous les patins.
        disque(64.0, 93.6, 5.0, 1.1, QColor(70, 55, 35, 90))
        disque(83.0, 90.6, 5.0, 1.1, QColor(70, 55, 35, 90))

        # Jambes : l'une d'appui, l'autre fléchie pour donner le mouvement.
        jambe((69.2, 49.0), (67.0, 68.0), (64.0, 89.2), jaune, violet)
        jambe((75.0, 49.0), (83.2, 66.0), (83.0, 86.2), jaune, violet)

        # Bras déployés, avec manches bouffantes.
        for epaule, coude, main, couleur in (
            ((68.0, 33.0), (61.0, 34.5), (57.0, 25.5), bleu),
            ((76.0, 33.0), (84.0, 31.0), (90.5, 36.5), rouge),
        ):
            path = QPainterPath(QPointF(*epaule))
            path.lineTo(*coude)
            path.lineTo(*main)
            tracer(path, noir, 4.0)
            tracer(path, couleur, 3.3)
            disque(*coude, 1.2, 1.2, jaune)
            disque(*main, 1.45, 1.45, "#8A5538")

            # Rubans flottant aux poignets.
            x, y = main
            sens = -1 if x < 72 else 1
            for i, ruban in enumerate((jaune, orange, blanc, violet)):
                courbe(
                    (x - sens * 0.6, y + 1.0),
                    (x + sens * (0.5 + i * 1.5), y + 5.0),
                    (x + sens * (-2.4 + i * 1.9), y + 10.5 + (i % 2) * 2),
                    ruban,
                    0.8,
                )

        # Buste : gilet bicolore.
        remplir(
            forme(
                (66.8, 31.2),
                (72.0, 29.4, 77.2, 31.2),
                (75.8, 45.0),
                (68.2, 45.0),
            ),
            rouge,
        )
        remplir(
            forme((72.0, 30.3), (77.2, 31.2), (75.8, 45.0), (72.0, 45.0)),
            bleu,
        )
        trait((72.0, 31.0), (72.0, 45.0), jaune, 0.7)

        # Petits miroirs cousus sur le costume.
        for x, y in ((69.6, 35.0), (74.4, 35.0), (69.9, 40.0), (74.1, 40.0)):
            disque(x, y, 1.05, 1.05, "#E9F7F8", contour=jaune, epaisseur=0.5)

        # Ceinture et jupe à franges multicolores.
        couleurs = (orange, jaune, "#2F9B66", bleu, violet, rouge)
        for i in range(12):
            x = 67.9 + i * 0.745
            ecart = (i - 5.5) * 0.62
            remplir(
                poly(
                    [
                        (x - 0.55, 45.0),
                        (x + 0.75, 45.0),
                        (x + ecart, 54.0 + (i % 2) * 1.8),
                    ]
                ),
                couleurs[i % len(couleurs)],
            )
        trait((68.0, 45.0), (76.0, 45.0), jaune, 1.8)

        # Col festonné.
        for i in range(5):
            disque(
                68.6 + i * 1.7,
                31.0 + (1.2 if i in (1, 2, 3) else 0.3),
                1.15,
                1.15,
                blanc,
            )

        # Plumes de la coiffe, derrière le chapeau.
        for angle, couleur in (
            (-162, violet),
            (-138, "#2F9B66"),
            (-115, orange),
            (-65, rouge),
            (-42, bleu),
            (-18, violet),
        ):
            a = math.radians(angle)
            x1, y1 = 72 + 3 * math.cos(a), 19.5 + 3 * math.sin(a)
            feuille(x1, y1, 10.0, 2.6, angle, couleur)

        # Visage entièrement masqué.
        disque(72.0, 25.0, 4.2, 4.8, blanc, contour=noir, epaisseur=0.45)
        for x in (70.3, 73.7):
            disque(x, 24.1, 0.95, 0.65, noir)
        trait((72.0, 24.8), (72.0, 26.4), orange, 0.65)
        courbe((70.3, 27.4), (72.0, 28.7), (73.7, 27.4), rouge, 0.75)
        for x in (69.2, 74.8):
            disque(x, 26.4, 0.65, 0.65, orange)

        # Haut chapeau conique orné.
        chapeau = poly([(67.3, 21.3), (72.0, 6.4), (76.7, 21.3)])
        remplir(chapeau, degrade_x(67.3, 76.7, "#FFE06A", jaune, orange))
        tracer(chapeau, noir, 0.35)
        trait((69.9, 13.3), (74.1, 13.3), rouge, 1.2)
        trait((68.5, 17.6), (75.5, 17.6), bleu, 1.4)
        trait((66.8, 21.4), (77.2, 21.4), violet, 1.5)
        disque(72.0, 6.2, 1.3, 1.3, rouge)
        disque(72.0, 15.5, 0.9, 0.9, "#E9F7F8")

    def ginger_thomas(x, y, echelle, angle):
        """Fleur en trompette jaune, emblème floral du territoire."""
        painter.save()
        painter.translate(x, y)
        painter.rotate(angle)
        painter.scale(echelle, echelle)
        # Tube puis cinq lobes arrondis.
        remplir(poly([(-1.1, 0.5), (1.1, 0.5), (0.35, 5.2), (-0.35, 5.2)]), orange)
        for i in range(5):
            a = math.radians(-90 + i * 72)
            disque(
                2.0 * math.cos(a),
                2.0 * math.sin(a),
                1.7,
                1.7,
                "#FFD51F",
                contour="#DB9A0C",
                epaisseur=0.25,
            )
        disque(0, 0, 1.25, 1.25, "#FFB514")
        for dx in (-0.5, 0, 0.5):
            trait((0, 0.2), (dx, 1.8), "#C55A18", 0.22)
        painter.restore()

    def sucrier(x, y):
        """Bananaquit (sucrier à ventre jaune), oiseau officiel du territoire."""
        # Pattes et queue.
        trait((x - 0.8, y + 2.4), (x - 1.0, y + 4.2), noir, 0.4)
        trait((x + 1.0, y + 2.4), (x + 1.0, y + 4.0), noir, 0.4)
        remplir(poly([(x - 2.5, y), (x - 6.8, y + 1.8), (x - 2.3, y + 2.0)]), noir)
        # Corps, ventre et tête.
        disque(x, y + 0.6, 3.5, 2.5, "#3A414B")
        remplir(
            forme(
                (x - 1.8, y + 1.4),
                (x + 1.0, y + 0.8, x + 3.6, y - 0.6),
                (x + 3.6, y + 3.2, x - 1.8, y + 1.4),
            ),
            "#FFD12E",
        )
        disque(x + 2.7, y - 1.7, 2.1, 2.0, noir)
        courbe((x + 1.0, y - 2.2), (x + 2.8, y - 3.4), (x + 4.6, y - 2.0), blanc, 0.7)
        disque(x + 3.4, y - 1.7, 0.38, 0.38, blanc)
        courbe((x + 4.5, y - 1.5), (x + 6.0, y - 1.4), (x + 6.7, y + 0.1), noir, 0.65)
        courbe((x - 2.2, y), (x, y - 0.4), (x + 0.8, y + 1.5), "#69727E", 0.55)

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

    def aplat(couleur, *points):
        p = QPainterPath(QPointF(*points[0]))
        for point in points[1:]:
            p.lineTo(*point)
        p.closeSubpath()
        painter.fillPath(p, QColor(couleur))

    def astre(x, y, r, couleur, n=5, creux=0.382, angle=-90):
        """Étoile à n branches."""
        points = []
        for i in range(2 * n):
            a, d = math.radians(angle + i * 180 / n), r * (creux if i % 2 else 1)
            points.append((x + d * math.cos(a), y + d * math.sin(a)))
        aplat(couleur, *points)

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

    def iles_vierges(l, h):
        """Aigle, rameau d'olivier et trois flèches entre un V et un I."""
        fond = (
            "136.7,11 139,12.9 137.3,17.3 134.5,21.6 130.2,24 129.3,26.4 124.1,28.6 "
            "122.7,31.3 118.6,32.6 117.6,34.9 113.8,36.4 112.5,38.5 107.4,39.7 "
            "107.4,41.9 104.5,46.2 97,49.4 91.1,49.4 91.4,51.7 96.7,58 98.4,64.9 "
            "101.8,66.7 103.5,66.4 106.4,54 104.2,53.5 109.8,43.1 110.4,54.2 "
            "112.7,50.1 110.5,49.3 118.7,40.7 116.1,52.5 114.2,51.1 106.9,65.8 "
            "115.3,56.1 113.4,54.8 123.1,48.3 118,59.2 116.7,57.2 107.3,68.3 "
            "108.1,71 106.9,73.2 102.9,74.3 104.4,77.9 101.7,89.2 99.2,85.9 "
            "95.7,87.6 95.8,85.6 93.8,87.9 93,83.8 89.3,83.5 98.4,73 100.4,72.7 "
            "99.1,69.4 93.6,66.7 93,67.5 84.7,59.6 91,68.3 91.7,71.5 81.4,82.8 "
            "78,81.9 75.3,85.8 73.1,84.8 71.9,81.8 68.8,83 58.3,71.5 58.9,68.4 "
            "65.3,59.6 57,67.5 56.4,66.7 50.6,69.7 49.6,72.8 53.3,79.2 50.5,79.7 "
            "46.9,74 43.2,73.3 42.3,68.5 39.4,69.3 36.7,68.3 42.3,66.3 36.6,65.9 "
            "33.6,62.8 41.1,63.3 34.2,61.1 32.9,59.5 39.7,59.5 37.5,57.8 33.6,57.8 "
            "31,55.1 37.8,55.5 31.5,52 29.8,48.3 36.4,52.5 36.1,50.6 30,46.9 "
            "28.1,43.8 27.9,42.8 31,43.4 35.1,47.5 31.7,42.1 32.2,37.5 35.1,40.7 "
            "36.3,48 37.7,40.1 38.7,41.9 39.1,45.3 37.3,49.2 38.1,52.2 40.8,45.3 "
            "41.5,48.6 39.4,52.5 39.7,55.7 42.4,49 43.6,53 41.5,56.6 41.9,59.9 "
            "44.7,53.5 45.8,57.6 43.4,62.4 44.6,64 47.1,57.1 47.9,61.2 46,64.8 "
            "49.6,61.5 48.4,66.7 51.6,64.8 53.4,57.9 59,49.6 53,49.4 45.7,46.3 "
            "42.6,42 42.5,39.7 37.6,38.5 36.1,36.4 32.4,34.9 31.4,32.6 26.9,31 "
            "26,28.6 20.6,26.3 19.5,23.7 15,21.1 15,11.5 53.8,23.4 55.9,26.4 "
            "53.8,31.5 55,32.9 57.5,31.9 57.5,27.8 65.9,29.5 64.4,27.8 67.8,25.2 "
            "66.7,24.5 68.5,23.6 70.5,18.9 68.9,17.2 64.6,18.3 65.3,15.6 71.8,11.5 "
            "75.9,11.5 79.4,14.7 82.1,22.7 80.6,23.2 84.2,26.2 82.6,27.5 84.2,29.5 "
            "92.5,27.8 92.5,31.9 95.4,32.9 96.2,31.5 94.1,26.5 96.3,23.3"
        )
        aigle = (
            "115.8,17.5 117.8,18.5 117.2,20.9 109.1,23.3 115.8,23 115,25.3 "
            "108.6,26.8 112.5,26.7 113.1,28.5 106.7,30.1 110.8,31 108.9,33.3 "
            "105,33.9 108.2,34 108.3,35.4 105.2,37.1 102,36.8 103.3,39.4 100.8,40.2 "
            "100,42.4 97.9,41.8 97,44.4 95.2,43.4 94.3,45.2 92.3,45.2 92.6,32.4 "
            "95.5,33.2 96.5,32.1 94.4,27.7 95.3,24.5 / 33.3,17.5 45.8,20.7 54.7,24.5 "
            "55.5,28.1 53.4,32.1 54.4,33.2 57.4,32.4 57.7,45.2 55.7,45.2 54.8,43.4 "
            "54.5,44.4 52.6,44.2 52,41.8 49.6,42.2 49.3,40.3 46.5,38.9 48,36.8 "
            "44.8,37.1 41.7,35.4 41.8,34 45,33.9 41.1,33.3 39.2,31 43.4,30.2 "
            "38.5,29.6 36.6,27.9 37.6,26.7 41.4,26.8 36.3,25.9 34,24.1 35.1,22.5 "
            "40.8,23.3 33,21.1 32,18.9 / 73.1,11.7 76,11.9 78.7,14.1 81.5,22.5 "
            "79.7,22.4 83.7,26.6 81.6,27.2 83.9,29.7 75,27.4 66.2,29.7 67,28.3 "
            "65.4,28.2 68.7,25 67.7,24.6 72.5,17.7 69.2,13.8 73.3,16.7 76,16.1 "
            "74,14.2 70.7,14.9 70.8,12.7 / 59.3,50.9 64.9,59.5 57.1,66.6 57.4,63.5 "
            "54.7,65.5 54.8,62.6 52,64.2 53.9,57.6 / 90.6,50.9 96.3,57.9 98,64.2 "
            "95.2,62.6 95.3,65.5 92.6,63.6 92.9,66.5 85,59.4 / 12.5,11.4 32.7,17.2 "
            "31.9,20.4 13.8,15.5 11.4,13.5 / 136.7,11.4 138.6,12.5 137.7,14.6 "
            "130.3,17.6 118.1,20.4 117.2,17.2 / 73.8,69.8 76.3,69.9 77.6,78.8 "
            "76.6,84.6 74.7,85.5 72.9,83.7 / 45.9,39.5 48.7,40.7 49.5,42.6 51.5,42.7 "
            "52.4,44.6 57.8,45.6 58.6,48.8 55.9,48.9 55.1,46.7 54.8,48.7 52.1,48.7 "
            "52.5,45.7 51,47.7 49,47.7 48.1,46.6 49.9,44.4 48,46.2 45.6,45.9 "
            "44.9,43.5 48.1,41.7 44,42.8 42.8,40.7 / 103.7,39.5 107.2,40.7 106,42.8 "
            "101.8,41.8 105,43.4 104.3,45.9 102.2,46.3 100.1,44.4 101.9,46.6 "
            "101,47.7 98.9,47.6 97.5,45.7 97.9,48.7 95.1,48.7 94.9,46.7 94.2,48.8 "
            "91.4,48.8 92.2,45.6 97.4,44.7 98.5,42.7 100.2,42.8 101.2,40.7 / "
            "15.1,19.3 33.5,23.9 36.9,26.5 34.7,27.1 19.6,23.4 15.9,21.6 / "
            "134.9,19.3 134,21.6 130.6,23.3 116.2,26.9 113.1,26.5 116.5,23.9 / "
            "54.4,63.7 53.7,66 56.7,64.4 56.6,66.3 50.6,69.2 49.4,72.3 48.3,70.9 "
            "46.9,71.3 46.6,73.8 44.5,73.3 45.9,69.3 44.3,70.6 44.1,73.2 43.2,72.6 "
            "44.6,68.3 42.5,71.9 43.4,68.1 50.4,67.1 / 95.6,63.7 99.4,67.1 "
            "105.9,67.4 107.7,70.9 107.3,72.1 106.7,69.2 105.3,68.3 106.7,72.8 "
            "105.9,73.1 104.4,69.3 105.4,73.6 103.2,73.7 104.2,71.8 102.5,70.4 "
            "100.9,72.8 99.4,69.1 93.4,66.3 93.3,64.4 96.3,66 / 136.9,15.6 "
            "136.2,18.1 132.8,19.5 117.8,23.3 115.5,22.2 / 12.9,15.6 34.5,22.2 "
            "33.6,23.4 31.8,23.3 18.3,19.9 14.1,18.3 / 20.2,24 36,27.7 39.3,30.3 "
            "25.2,28.1 20.8,26 / 129.8,24 129.1,26.1 124.5,28.2 110.7,30.3 "
            "113.9,27.7 / 72.8,68.5 71.4,82 69.1,82.8 68.2,80 / 77,68.5 80.3,74.5 "
            "81.8,80.6 80.4,82.9 78,80.9 / 123.4,28.9 123.4,30.3 121.3,31.6 "
            "108.7,33.8 111.2,31.2 / 26.5,28.9 38.7,31.2 41.3,33.8 29.6,31.9 27,30.7 "
            "/ 79.3,67.8 83.7,75.2 84,79.8 82.2,80.2 77.9,68.8 / 70.7,67.8 72.1,68.8 "
            "67.8,80.2 66,79.9 65.7,77.2 / 68.9,66.6 70.3,67.5 65.1,78.4 63.7,77.4 "
            "63.7,74.9 / 81.1,66.6 86.5,75.9 84.9,78.4 79.7,67.5 / 84.2,63.8 "
            "90.3,72.1 88.6,73.8 82.9,65.1 / 65.7,63.9 67.1,65.1 61.4,73.9 59.8,73.1 "
            "60.1,70.9 / 117.8,32.9 117.4,34.6 113.6,36.1 107.1,36.8 109.1,34.5 / "
            "32.1,32.9 40.9,34.5 42.9,36.8 34.3,35.5 / 67.4,65.3 68.6,66.3 63.1,76 "
            "61.9,75.2 62.2,72.6 / 82.5,65.3 88.2,73.9 86.9,76 81.4,66.3 / 36.8,36.6 "
            "46.5,37.6 46,39.1 39,38.8 / 112.9,36.6 112.2,38.3 108.4,39.3 104,39.1 "
            "103.5,37.6 / 85.5,62.7 91.4,70.4 90.7,71.9 84.5,63.5 / 64.4,62.7 "
            "65.4,63.5 59.3,71.9 59.1,68.8"
        )
        bleu = (
            "8.4,38.6 13.9,38.6 13.1,40.5 17.8,55.4 22.6,40.8 21.8,38.6 27,38.6 "
            "19.8,58.9 20.2,61.3 15.1,61.3 15.7,59.1 / 134.3,38.6 139.2,38.6 "
            "138.3,40 138.3,59.9 139.3,61.3 134.3,61.3 135.2,60 135.2,40 / 103,71.1 "
            "103.6,72.2 100.2,76.5 100.9,79.1 94.1,87.2 93.4,83.5 90,83.2 96.8,75.2 "
            "99.2,75.8 / 118.1,41.8 115.9,51.8 114.2,50.4 105.7,66.8 104.5,66.5 "
            "113.3,49.7 111.2,49.1 / 122.3,49.2 118,58.5 116.8,56.6 107.3,67.8 "
            "106.2,67.2 115.9,55.8 114,54.7 / 109.5,44.3 109.9,54.7 107.9,53.6 "
            "105.7,63.2 103.7,66.5 106.9,53.5 104.7,53.3 / 103.3,77.3 104,78.1 "
            "101.5,88.4 98.9,85.7 / 102.4,74.4 103.5,76.2 98.5,85.6 97.7,83.6 "
            "101.3,79.3 100.6,76.6"
        )
        rameau = (
            "32.3,38 34.9,40.9 36.4,49 36.8,43.6 37.8,41.1 38.5,42.4 38.8,45.4 "
            "37,49.2 38.3,53.5 38.8,49.1 40.8,46.6 41.1,49 39,52.8 40,57.2 40.7,53.6 "
            "42.8,50.7 43.2,53.3 41.1,56.9 42.2,61.5 44.9,54.8 45.2,58.4 42.9,61.6 "
            "44.1,64.7 47.2,58.6 47.6,60.1 45.5,66.6 40.6,68.8 37.4,68.4 43.5,67 "
            "41.6,65.6 37.4,65.8 34.8,64.1 39.7,63.5 42.1,64.4 40.4,62.1 36,61.6 "
            "33.6,60 38.2,59.5 40.7,61.3 38.9,58.1 34.1,57.6 31.8,55.6 38.8,56.9 "
            "36.7,53.8 31.6,51.6 30.5,49.6 33.7,50.3 37.1,53.3 36.4,50.4 30.5,46.9 "
            "28.5,43.9 30.9,43.8 35.6,48.2 32,42.1 / 47.9,71.4 53.4,78.8 50.4,79.1 "
            "46.6,72.8"
        )
        ecu = "58,41 92,41 92,46 90,54 85,61 75,67 65,61 60,54 58,46"
        chef = (
            "75,27.9 82.7,30.1 87.8,29.8 92.2,28.4 92.2,40.7 57.8,40.8 57.8,28.4 "
            "62.2,29.8 67.4,30.1"
        )
        pals = (
            "71.2,41.2 73.5,41.2 73.5,65.4 71.2,64 / 76.6,41.2 78.8,41.2 78.8,64 "
            "76.6,65.4 / 81.9,41.2 84.2,41.2 84.2,59.5 82,61.7 / 65.8,41.2 68.1,41.2 "
            "68.1,61.7 65.8,59.6 / 60.5,41.2 62.7,41.2 62.7,56.1 60.5,52.3 / "
            "87.3,41.2 89.5,41.2 89.5,52.3 87.3,56"
        )
        k = h / 100
        bandeau(0, 0, l, h, "#FFFFFF")
        releve("#2E2210", fond, k)
        for couleur, contours in (
            ("#F4C53D", aigle),
            ("#0081C6", bleu),
            ("#369443", rameau),
            ("#FFFFFF", ecu),
            ("#162667", chef),
            ("#A60032", pals),
        ):
            releve(couleur, contours, k)

    def etats_unis(l, h):
        """Bannière étoilée : treize bandes, cinquante étoiles."""
        for i in range(13):
            bandeau(0, i * h / 13, l, h / 13 + 0.05, "#FFFFFF" if i % 2 else "#BF0A30")
        cl, ch = 0.4 * l, 7 * h / 13
        bandeau(0, 0, cl, ch, "#00205B")
        for j in range(9):
            for i in range(6 - j % 2):
                x = cl * (1 + 2 * i + j % 2) / 12
                astre(x, ch * (j + 1) / 10, 0.031 * h, "#FFFFFF")

    painter.save()

    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        # 1.1 -- Ciel des alizés -----------------------------------------------
        painter.fillRect(
            QRectF(0, 0, 100, 41),
            degrade_y(0, 41, "#4FA9DD", "#94D2EA", "#E4F4EC"),
        )
        halo = QRadialGradient(QPointF(49, 13), 13)
        halo.setColorAt(0.0, QColor(255, 241, 170, 220))
        halo.setColorAt(1.0, QColor(255, 241, 170, 0))
        painter.fillRect(QRectF(36, 0, 26, 27), halo)
        disque(49, 13, 5.2, 5.2, "#FFE475")

        nuage(18, 23, 1.0)
        nuage(52, 27, 0.6)
        nuage(96, 17, 0.75)

        # 1.2 -- Îles et cayes à l'horizon -------------------------------------
        remplir(
            forme(
                (23, 40.5),
                (35, 29.0, 43, 35.0),
                (50, 30.0, 58, 36.5),
                (64, 40.0, 68, 40.5),
            ),
            "#7BAEAD",
        )
        remplir(
            forme(
                (55, 40.5),
                (66, 36.0, 72, 37.0),
                (84, 27.0, 91, 34.0),
                (96, 36.0, 102, 33.0),
                (102, 40.5),
            ),
            "#579391",
        )

        # 1.3 -- Mer des Caraïbes et récif -------------------------------------
        painter.fillRect(
            QRectF(0, 40, 100, 60),
            degrade_y(40, 85, "#14699B", "#1C94B4", "#35BFBE", "#9CE5D3"),
        )
        for x, y, rx, ry in (
            (45, 62, 19, 5.5),
            (59, 72, 14, 3.6),
            (95, 65, 13, 4.2),
        ):
            disque(x, y, rx, ry, QColor(150, 232, 208, 100))
        for x, y, rx in ((40, 67, 4.0), (90, 59, 3.5), (55, 75, 3.0)):
            disque(x, y, rx, 1.1, QColor(25, 105, 112, 85))

        for x, y, w in (
            (33, 43.5, 6),
            (80, 45, 8),
            (91, 52, 6),
            (37, 72, 5),
            (50, 68, 7),
            (90, 72, 6),
            (58, 58, 5),
        ):
            courbe((x, y), (x + w / 2, y - 0.9), (x + w, y), "#CFF2EC", 0.35)

        voilier(58.5, 47.5, 0.95)

        # 1.4 -- Trunk Cay, l'îlot emblématique de Trunk Bay -------------------
        disque(43.5, 57.2, 12.2, 3.1, QColor(185, 244, 220, 170))
        disque(43.5, 56.4, 9.5, 2.0, sable)
        remplir(
            forme(
                (35.5, 56.0),
                (37.0, 51.0, 41.0, 52.0),
                (44.0, 48.2, 47.5, 52.0),
                (51.5, 51.5, 51.8, 56.0),
                (44.0, 57.4, 35.5, 56.0),
            ),
            vert,
        )
        for x, y, r in ((39, 54, 2.0), (44, 52.8, 2.3), (48.5, 54.3, 1.8)):
            disque(x, y, r, r * 0.72, vert_clair)
        palmier(41.5, 53.0, 39.3, 45.5, 4.6)
        palmier(46.0, 53.0, 48.3, 47.0, 4.0)

        # 1.5 -- Plage de sable blanc ------------------------------------------
        plage = forme(
            (0, 74),
            (22, 72, 42, 81),
            (65, 90, 100, 77),
            (100, 100),
            (0, 100),
        )
        remplir(plage, degrade_y(76, 100, sable, sable_ombre))
        # Liseré d'écume le long du rivage.
        ecume = QPainterPath(QPointF(28, 75.8))
        ecume.quadTo(35, 77.8, 42, 81)
        ecume.quadTo(65, 90, 100, 77)
        tracer(ecume, "#FFFFFF", 1.25)
        for x, y in ((48, 91), (55, 94), (72, 96), (92, 89), (96, 95), (43, 97)):
            disque(x, y, 0.45, 0.3, "#C3AA78")

        # 1.6 -- Colline verdoyante et moulin à sucre --------------------------
        remplir(
            forme(
                (0, 63),
                (9, 68.0, 24, 71.0),
                (38, 73.0, 46, 83.5),
                (30, 91.0, 0, 89),
            ),
            degrade_y(63, 90, vert_clair, vert, vert_sombre),
        )
        moulin_a_sucre()

        # Buissons au pied de la tour.
        for x, y, r in (
            (2, 75, 4.5),
            (7, 79, 3.6),
            (32, 77, 3.8),
            (36.5, 80, 3.0),
            (28.5, 80, 2.4),
        ):
            disque(x, y, r, r * 0.75, vert_sombre)
            disque(x - r * 0.25, y - r * 0.25, r * 0.65, r * 0.45, vert)

        # 1.7 -- Mocko Jumbie --------------------------------------------------
        mocko_jumbie()

        # 1.8 -- Premier plan : Ginger Thomas et sucrier -----------------------
        courbe((-2, 93), (16, 86), (41, 93.5), bois, 1.1)
        for x, y, angle in (
            (2, 92, -125),
            (6, 90.5, 70),
            (13, 89.5, -65),
            (17, 89.5, 55),
            (31, 91, -40),
            (35, 92, 45),
            (40, 93.5, -15),
            (11, 90, 125),
        ):
            feuille(x, y, 7.0, 2.4, angle, vert)
        ginger_thomas(6.5, 87.0, 1.2, -18)
        ginger_thomas(13.5, 93.5, 1.05, 155)
        ginger_thomas(2.5, 96.0, 0.9, 210)
        ginger_thomas(36.0, 95.5, 0.85, 165)
        sucrier(24.0, 85.3)

        # 1.9 -- Drapeaux des îles Vierges et des États-Unis -------------------
        encadrer(3, 3, 15.6, 10.4, iles_vierges)
        encadrer(21.2, 3, 19.76, 10.4, etats_unis)
    finally:
        painter.restore()
