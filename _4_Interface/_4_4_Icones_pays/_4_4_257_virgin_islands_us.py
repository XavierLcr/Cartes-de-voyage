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
        halo = QRadialGradient(QPointF(14, 13), 13)
        halo.setColorAt(0.0, QColor(255, 241, 170, 220))
        halo.setColorAt(1.0, QColor(255, 241, 170, 0))
        painter.fillRect(QRectF(0, 0, 28, 27), halo)
        disque(14, 13, 5.2, 5.2, "#FFE475")

        nuage(34, 16, 1.0)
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

    finally:
        painter.restore()
