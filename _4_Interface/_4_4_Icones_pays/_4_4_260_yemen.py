################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.260 – Yémen                                                              #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math
import random

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QLinearGradient, QPainter, QPainterPath, QPen

# 1 -- Fonction de création du dessin ------------------------------------------


def draw_yemen_icon(
    painter: QPainter,
    centre: QPointF,
    taille: float,
):
    """Palais Dar al-Hajar, perché sur son rocher de grès (zone 100 x 100)."""

    hasard = random.Random(4260)  # dessin identique à chaque affichage

    # Perspective à deux points de fuite, sur l'horizon y = 78.
    # Le palais est vu d'un angle : face gauche (éclairée), face droite (ombre).
    horizon = 78
    coin_x = 57
    dist = {"G": 256, "D": 244}

    def P(cote, u, yc):
        """Point d'une face : u = distance à l'arête centrale, yc = hauteur
        (ordonnée à l'arête) ; les horizontales fuient vers l'horizon."""
        k = 1 - u / dist[cote]
        x = coin_x - u if cote == "G" else coin_x + u
        return (x, horizon + (yc - horizon) * k)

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
        painter.setPen(Qt.PenStyle.NoPen)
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

    def face(cote, u0, u1, y_bas, y_haut):
        return poly(
            [
                P(cote, u0, y_bas),
                P(cote, u0, y_haut),
                P(cote, u1, y_haut),
                P(cote, u1, y_bas),
            ]
        )

    def pierre(cote, u0, u1, y_bas, y_haut, couleurs, assises=True):
        """Mur de pierre, avec assises et joints en quinconce."""
        zone = face(cote, u0, u1, y_bas, y_haut)
        xs = [P(cote, u0, y_bas)[0], P(cote, u1, y_bas)[0]]
        remplir(zone, degrade_x(min(xs), max(xs), *couleurs))
        if assises:
            painter.save()
            painter.setClipPath(zone, Qt.ClipOperation.IntersectClip)
            y = y_bas - 1.6
            rang = 0
            while y > y_haut:
                trait(P(cote, u0, y), P(cote, u1, y), QColor(30, 22, 18, 80), 0.18)
                u = u0 + (0.8 if rang % 2 else 0.0)
                while u < u1:
                    trait(
                        P(cote, u, y), P(cote, u, y - 1.6), QColor(30, 22, 18, 55), 0.15
                    )
                    u += 2.6
                y -= 1.6
                rang += 1
            painter.restore()

    def bandeau(cote, u0, u1, y):
        """Corniche de plâtre blanc, soulignée d'une frise en zigzag."""
        remplir(face(cote, u0, u1, y, y - 0.9), "#F7F0DE")
        remplir(face(cote, u0, u1, y, y + 0.35), QColor(60, 40, 30, 110))
        u = u0
        while u < u1 - 0.8:
            trait(P(cote, u, y - 0.15), P(cote, u + 0.8, y - 0.75), "#C8B48E", 0.15)
            trait(
                P(cote, u + 0.8, y - 0.75), P(cote, u + 1.6, y - 0.15), "#C8B48E", 0.15
            )
            u += 1.6

    def baie(cote, uc, demi, y_bas, y_haut, vitrail=True):
        """Fenêtre à arc, encadrée de plâtre, avec vitrail en éventail."""
        rise = demi * 1.05
        y_sp = y_haut + rise

        def arc(demi_, rise_, ysp_, n=10):
            return [
                P(
                    cote,
                    uc + demi_ * math.cos(math.pi * (1 - k / n)),
                    ysp_ - rise_ * math.sin(math.pi * (1 - k / n)),
                )
                for k in range(n + 1)
            ]

        cadre = poly(
            [P(cote, uc - demi - 0.55, y_bas + 0.3), P(cote, uc - demi - 0.55, y_sp)]
            + arc(demi + 0.55, rise + 0.55, y_sp)
            + [P(cote, uc + demi + 0.55, y_bas + 0.3)]
        )
        remplir(cadre, "#F7F0DE")
        verre = poly(
            [P(cote, uc - demi, y_bas), P(cote, uc - demi, y_sp)]
            + arc(demi, rise, y_sp)
            + [P(cote, uc + demi, y_bas)]
        )
        remplir(verre, "#25363A")
        painter.save()
        painter.setClipPath(verre, Qt.ClipOperation.IntersectClip)
        # Éventail coloré (qamariyya)
        couleurs = ("#2F86B8", "#E8B33F", "#C9503A", "#3F9A66", "#2F86B8")
        centre_arc = P(cote, uc, y_sp)
        pts = arc(demi, rise, y_sp, 5)
        if vitrail:
            for k in range(5):
                remplir(poly([centre_arc, pts[k], pts[k + 1]]), couleurs[k])
                trait(centre_arc, pts[k], "#F7F0DE", 0.16)
        # Petits carreaux en dessous
        for yy in (y_sp + 1.2, y_sp + 2.6):
            if yy < y_bas:
                trait(P(cote, uc - demi, yy), P(cote, uc + demi, yy), "#F7F0DE", 0.18)
        trait(P(cote, uc, y_sp), P(cote, uc, y_bas), "#F7F0DE", 0.2)
        painter.restore()

    def fenetre(cote, uc, demi, y_bas, y_haut, volets=True):
        """Fenêtre rectangulaire à volets de bois."""
        remplir(
            face(cote, uc - demi - 0.5, uc + demi + 0.5, y_bas + 0.4, y_haut - 0.4),
            "#F2E8D0",
        )
        remplir(face(cote, uc - demi, uc + demi, y_bas, y_haut), "#1F2D31")
        if volets:
            remplir(
                face(cote, uc - demi + 0.2, uc - 0.1, y_bas - 0.2, y_haut + 0.2),
                "#7A4A2E",
            )
            remplir(
                face(cote, uc + 0.1, uc + demi - 0.2, y_bas - 0.2, y_haut + 0.2),
                "#6C4128",
            )

    def merlons(cote, u0, u1, y, pas=2.4):
        """Parapet de plâtre aux merlons pointus."""
        remplir(face(cote, u0, u1, y, y - 1.1), "#F7F0DE")
        u = u0 + pas / 2
        while u < u1 - 0.5:
            remplir(
                poly(
                    [
                        P(cote, u - 0.8, y - 1.1),
                        P(cote, u, y - 2.9),
                        P(cote, u + 0.8, y - 1.1),
                    ]
                ),
                "#F7F0DE",
            )
            u += pas

    painter.save()

    try:

        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        # 1.1 -- Ciel
        painter.fillRect(
            QRectF(0, 0, 100, 100), degrade_y(0, 78, "#4E9EDC", "#A9D3EA", "#F6E6C4")
        )
        for x, y, e in ((12, 13, 1.2), (74, 9, 1.0), (88, 22, 0.8)):
            for dx, dy, r in ((0, 0, 4), (4.4, -1.8, 5.2), (9.5, 0, 4), (5, 1.4, 5.6)):
                disque(
                    x + dx * e,
                    y + dy * e,
                    r * e * 1.25,
                    r * e * 0.6,
                    QColor(255, 255, 255, 215),
                )

        # 1.2 -- Montagnes lointaines, aux versants en terrasses
        for points, couleur in (
            (
                [
                    (0, 66),
                    (0, 52),
                    (10, 45),
                    (20, 52),
                    (33, 40),
                    (46, 53),
                    (58, 44),
                    (72, 54),
                    (86, 42),
                    (100, 52),
                    (100, 70),
                ],
                "#B19C94",
            ),
            (
                [
                    (0, 70),
                    (0, 60),
                    (12, 54),
                    (26, 62),
                    (40, 52),
                    (55, 62),
                    (70, 54),
                    (84, 62),
                    (100, 55),
                    (100, 74),
                ],
                "#C4A586",
            ),
        ):
            remplir(poly(points), couleur)
        for x0, x1, y in ((4, 22, 62), (46, 66, 59), (70, 94, 60), (28, 46, 64)):
            for k in range(3):
                trait(
                    (x0, y + k * 2.3),
                    (x1 - k * 2, y + k * 2.3 - 1.2),
                    QColor(120, 95, 70, 90),
                    0.3,
                )

        # 1.3 -- Vallée verdoyante, champs en terrasses
        remplir(
            poly([(0, 74), (100, 74), (100, 100), (0, 100)]),
            degrade_y(74, 100, "#9DB66A", "#7BA04E", "#5C8A3E"),
        )
        for k in range(8):
            y = 76 + k * 3.0 + k * k * 0.12
            ondul = forme(
                (0, y),
                (25, y - 1.4, 50, y),
                (75, y + 1.4, 100, y - 0.4),
                (100, y + 1.0),
                (75, y + 2.4, 50, y + 1.0),
                (25, y - 0.4, 0, y + 1.0),
            )
            remplir(
                ondul, QColor(215, 200, 120, 70) if k % 2 else QColor(60, 110, 50, 60)
            )
            painter.setPen(QPen(QColor(130, 105, 80, 150), 0.35))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            tr = QPainterPath(QPointF(0, y))
            tr.quadTo(25, y - 1.4, 50, y)
            tr.quadTo(75, y + 1.4, 100, y - 0.4)
            painter.drawPath(tr)
            painter.setPen(Qt.PenStyle.NoPen)

        # 1.4 -- Rocher : un éperon de grès large, stratifié et irrégulier
        # Le sommet rejoint exactement l'assise du palais ; les épaules débordent
        # ensuite largement de chaque côté avant de se resserrer vers le pied.
        base_rocher, sol_rocher = 66, 94

        # Face gauche, éclairée : épaule plus large et avancée
        rg = poly(
            [
                P("G", 0, base_rocher),
                P("G", 40, base_rocher),
                P("G", 45, 67.5),
                P("G", 49, 70.5),
                P("G", 51, 74.5),
                P("G", 49, 78),
                P("G", 46, 81),
                P("G", 42, 84.5),
                P("G", 38, 88),
                P("G", 31, 91.5),
                P("G", 21, 94),
                P("G", 10, 94.5),
                P("G", 3, 94),
                P("G", 0, sol_rocher),
            ]
        )
        remplir(
            rg,
            degrade_x(
                P("G", 51, 74)[0],
                P("G", 0, 74)[0],
                "#D9A36D",
                "#C98D5C",
                "#A96F49",
            ),
        )

        # Face droite, plus sombre : elle est légèrement moins large
        rd = poly(
            [
                P("D", 0, base_rocher),
                P("D", 32, base_rocher),
                P("D", 37, 68),
                P("D", 41, 71.5),
                P("D", 42, 75.5),
                P("D", 40, 79),
                P("D", 37, 82.5),
                P("D", 34, 86),
                P("D", 30, 89.5),
                P("D", 24, 92),
                P("D", 16, 94),
                P("D", 8, 94),
                P("D", 2, sol_rocher),
                P("D", 0, sol_rocher),
            ]
        )
        remplir(
            rd,
            degrade_x(
                P("D", 0, 74)[0],
                P("D", 42, 74)[0],
                "#A87550",
                "#875A40",
                "#684633",
            ),
        )

        # Strates horizontales, interrompues par les décrochements du rocher
        for cote, zone, longueur in (("G", rg, 51), ("D", rd, 42)):
            painter.save()
            painter.setClipPath(zone, Qt.ClipOperation.IntersectClip)

            for yc in (70.5, 74, 77.5, 81, 84.5, 88, 91):
                pts = []
                u = 0
                while u <= longueur + 2:
                    pts.append(P(cote, u, yc + hasard.uniform(-0.45, 0.45)))
                    u += 3.2

                for a, b in zip(pts, pts[1:]):
                    trait(
                        a,
                        b,
                        (
                            QColor(250, 218, 174, 105)
                            if cote == "G"
                            else QColor(205, 157, 113, 65)
                        ),
                        0.34,
                    )
                    trait(
                        (a[0], a[1] + 0.5),
                        (b[0], b[1] + 0.5),
                        QColor(70, 42, 30, 85),
                        0.26,
                    )

            # Deux lèvres rocheuses plus marquées donnent du relief au massif.
            if cote == "G":
                for u0, u1, y in ((4, 48, 77.5), (8, 42, 85.5)):
                    trait(
                        P(cote, u0, y),
                        P(cote, u1, y - 0.8),
                        QColor(245, 205, 158, 115),
                        0.65,
                    )
                    trait(
                        P(cote, u0, y + 0.65),
                        P(cote, u1, y - 0.15),
                        QColor(91, 54, 35, 115),
                        0.35,
                    )
            else:
                for u0, u1, y in ((3, 40, 78), (7, 35, 86)):
                    trait(
                        P(cote, u0, y),
                        P(cote, u1, y - 0.8),
                        QColor(216, 166, 120, 80),
                        0.55,
                    )
                    trait(
                        P(cote, u0, y + 0.65),
                        P(cote, u1, y - 0.15),
                        QColor(54, 34, 26, 105),
                        0.32,
                    )

            # Fissures courtes, plutôt verticales, pour casser les strates.
            for _ in range(5):
                u = hasard.uniform(4, longueur - 3)
                yc0 = hasard.uniform(69, 76)
                a = P(cote, u, yc0)
                b = P(
                    cote,
                    u + hasard.uniform(-1.5, 1.5),
                    yc0 + hasard.uniform(5, 12),
                )
                trait(a, b, QColor(70, 42, 30, 95), 0.32)

            painter.restore()

        # Éboulis au pied : concentrés dans la partie basse du massif
        for _ in range(24):
            u = hasard.uniform(0, 21)
            x, y = P("G", u, sol_rocher + hasard.uniform(-0.2, 1.2))
            disque(
                x,
                y,
                hasard.uniform(1.3, 2.4),
                hasard.uniform(0.8, 1.4),
                hasard.choice(("#8A5C40", "#A8734E", "#6F4B38")),
            )
        for _ in range(15):
            u = hasard.uniform(0, 17)
            x, y = P("D", u, sol_rocher + hasard.uniform(-0.2, 1.2))
            disque(
                x,
                y,
                hasard.uniform(1.2, 2.2),
                hasard.uniform(0.8, 1.3),
                hasard.choice(("#6F4B38", "#5E3F30")),
            )

        # Ombre portée du rocher sur la vallée
        remplir(
            poly(
                [
                    P("D", 0, sol_rocher),
                    P("D", 36, sol_rocher),
                    (100, 94.5),
                    (100, 98),
                    (58, 99),
                ]
            ),
            QColor(30, 50, 30, 85),
        )

        # 1.5 -- Palais : étages de pierre sombre, puis de brique et de plâtre
        # Le palais garde ses détails, mais son emprise est un peu plus étroite
        # que celle du rocher : il doit clairement apparaître perché dessus.
        painter.save()
        painter.translate(57, 66)
        painter.scale(0.90, 0.94)
        painter.translate(-57, -66)

        # Tranche inférieure (pierre sombre, intégrée au rocher)
        pierre("G", 0, 26, 66, 50, ("#7A6556", "#6A584B", "#5B4A3F"))
        pierre("G", 26, 40, 66, 58, ("#7A6556", "#6A584B", "#5B4A3F"))
        pierre("D", 0, 18, 66, 50, ("#6A584B", "#574739", "#463A31"))
        pierre("D", 18, 32, 66, 58, ("#6A584B", "#574739", "#463A31"))
        # Étages moyens (pierre brun-rouge)
        pierre("G", 0, 26, 50, 34, ("#BE8658", "#B07A52", "#9B6846"))
        pierre("G", 26, 40, 58, 42, ("#BE8658", "#B07A52", "#9B6846"))
        pierre("D", 0, 18, 50, 34, ("#A9714C", "#8E5C3F", "#7A4E37"))
        pierre("D", 18, 32, 58, 48, ("#A9714C", "#8E5C3F", "#7A4E37"))
        # Tour haute : brique claire
        pierre("G", 0, 22, 34, 21, ("#C58F5F", "#B88454", "#A5724A"), assises=False)
        pierre("D", 0, 15, 34, 21, ("#A9714C", "#946043", "#7E4F38"), assises=False)
        # Mafraj (salon du sommet), tout en plâtre blanc
        remplir(
            face("G", 0, 16, 21, 14),
            degrade_x(P("G", 16, 18)[0], P("G", 0, 18)[0], "#F6EEDA", "#FBF6E8"),
        )
        remplir(
            face("D", 0, 11, 21, 14),
            degrade_x(P("D", 0, 18)[0], P("D", 11, 18)[0], "#E6DAC0", "#D5C6A6"),
        )

        # Bandeaux de plâtre entre les étages
        for y in (58, 50, 42, 34, 27, 21):
            if y >= 42:
                bandeau("G", 0, 26 if y >= 50 else 26, y)
            if y >= 34:
                bandeau("G", 0, 22 if y < 34 else 26, y) if y >= 34 else None
        bandeau("G", 0, 22, 27)
        bandeau("G", 0, 22, 21)
        bandeau("G", 26, 40, 58)
        bandeau("G", 26, 40, 50)
        bandeau("G", 26, 40, 42)
        for y in (58, 50, 42, 34):
            bandeau("D", 0, 18, y)
        for y in (27, 21):
            bandeau("D", 0, 15, y)
        bandeau("D", 18, 32, 58)
        bandeau("D", 18, 32, 50)

        # Fenêtres : étage par étage, plus ornées vers le haut
        # Rez-de-rocher : meurtrières
        for uc in (5, 13, 21, 31):
            fenetre("G", uc, 0.9, 63.5, 59.5, volets=False)
        for uc in (5, 13, 25):
            fenetre("D", uc, 0.9, 63.5, 59.5, volets=False)
        # Étage 2 : fenêtres à volets
        for uc in (5, 13, 21, 32):
            fenetre("G", uc, 1.6, 56.5, 51.5)
        for uc in (5, 12.5, 24):
            fenetre("D", uc, 1.6, 56.5, 51.5)
        # Étage 3 : baies cintrées
        for uc in (4.5, 12, 19.5, 32):
            baie("G", uc, 1.7, 48.5, 43.2, vitrail=False)
        for uc in (4.5, 12.5):
            baie("D", uc, 1.7, 48.5, 43.2, vitrail=False)
        # Étage 4 : baies à vitrail
        for uc in (4.5, 12, 19.5):
            baie("G", uc, 1.7, 40.8, 35.2)
        for uc in (4.5, 12.5):
            baie("D", uc, 1.7, 40.8, 35.2)
        # Étages 5 et 6 : tour haute
        for uc in (4, 10.5, 17):
            baie("G", uc, 1.6, 32.6, 28.2)
        for uc in (4.5, 10.5):
            baie("D", uc, 1.6, 32.6, 28.2)
        for uc in (4, 10.5, 17):
            baie("G", uc, 1.6, 25.4, 22.2)
        for uc in (4.5, 10.5):
            baie("D", uc, 1.6, 25.4, 22.2)
        # Mafraj : grandes baies
        for uc in (3.6, 8, 12.4):
            baie("G", uc, 1.5, 20, 14.9)
        for uc in (3.6, 7.8):
            baie("D", uc, 1.5, 20, 14.9)

        # Parapets et pinacles
        merlons("G", 0, 26, 34)
        merlons("D", 0, 18, 34)
        merlons("G", 0, 22, 21, pas=2.2)
        merlons("D", 0, 15, 21, pas=2.2)
        merlons("G", 0, 16, 14, pas=2.0)
        merlons("D", 0, 11, 14, pas=2.0)
        merlons("G", 26, 40, 42)
        merlons("D", 18, 32, 48)

        # Voile d'ombre sur les faces tournées à droite
        for u0, u1, yb, yh in (
            (0, 18, 66, 34),
            (18, 32, 66, 48),
            (0, 15, 34, 21),
            (0, 11, 21, 14),
        ):
            remplir(face("D", u0, u1, yb, yh), QColor(40, 24, 18, 70))
        # Arête centrale éclairée
        for yb, yh in ((66, 34), (34, 21), (21, 14)):
            trait(P("G", 0, yb), P("G", 0, yh), QColor(255, 235, 200, 140), 0.45)

        painter.restore()

        # 1.6 -- Arbres de la vallée et premier plan
        for x, y, e in ((8, 92, 1.0), (94, 94, 0.9), (86, 88, 0.7)):
            trait((x, y + 2), (x + 0.3, y - 4 * e), "#5C4330", 0.8 * e)
            for dx, dy, r in (
                (0, -6, 3.4),
                (-2.6, -4.6, 2.8),
                (2.6, -4.8, 2.8),
                (0, -3.4, 3.2),
            ):
                disque(
                    x + dx * e,
                    y + dy * e,
                    r * e,
                    r * e * 0.8,
                    hasard.choice(("#3F7A3A", "#4E8F42")),
                )
        for x, y in ((24, 97), (46, 96), (64, 98), (78, 95)):
            for dx in (-1.5, -0.5, 0.5, 1.5):
                trait((x + dx * 0.3, y + 1), (x + dx, y - 1.8), "#4C7F3A", 0.4)
        # Buissons au pied du rocher
        for x, y, r in (
            (22, 92, 2.6),
            (28, 93.5, 2.0),
            (66, 92, 2.4),
            (72, 93.6, 1.9),
            (14, 96, 2.8),
            (82, 97, 2.6),
        ):
            disque(x, y, r * 1.3, r * 0.8, "#3E7A3A")
            disque(x - r * 0.3, y - r * 0.3, r * 0.8, r * 0.5, "#5C9A48")

    finally:
        painter.restore()
