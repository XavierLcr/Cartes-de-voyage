################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.170 – Chypre du Nord                                                     #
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


def draw_northern_cyprus_icon(painter: QPainter, centre: QPointF, taille: float):
    """Fort de Kyrenia (Girne) et son vieux port, sous le Beşparmak (100 x 100)."""

    hasard = random.Random(4170)  # dessin identique à chaque affichage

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

    def creneaux(x0, x1, y, h, pas, couleur, ombre=None):
        x = x0
        while x < x1 - 0.2:
            largeur = min(pas * 0.55, x1 - x)
            painter.fillRect(QRectF(x, y - h, largeur, h + 0.3), QColor(couleur))
            if ombre:
                painter.fillRect(
                    QRectF(x + largeur * 0.62, y - h, largeur * 0.38, h + 0.3),
                    QColor(ombre),
                )
            x += pas

    def drapeau(x0, y0, l, h):
        """Drapeau blanc à deux bandes rouges, croissant et étoile, qui flotte."""

        def pt(u, v):
            return (
                x0 + u * l / 22,
                y0 + v * h / 14 + 0.5 * (u / 22) * math.sin(u * 0.55),
            )

        def rect(u0, u1, v0, v1, couleur):
            haut = [pt(u0 + (u1 - u0) * k / 8, v0) for k in range(9)]
            bas = [pt(u1 - (u1 - u0) * k / 8, v1) for k in range(9)]
            remplir(poly(haut + bas), couleur)

        rect(0, 22, 0, 14, "#FFFFFF")
        rect(0, 22, 1.2, 2.6, "#D80027")
        rect(0, 22, 11.4, 12.8, "#D80027")
        cx_, cy_ = pt(11, 7)
        painter.save()
        painter.translate(cx_, cy_)
        croissant = QPainterPath()
        croissant.addEllipse(QPointF(-0.5, 0), 2.6 * l / 22 * 1.6, 2.6 * l / 22 * 1.6)
        creux = QPainterPath()
        creux.addEllipse(QPointF(0.7, 0), 2.2 * l / 22 * 1.6, 2.2 * l / 22 * 1.6)
        painter.fillPath(croissant.subtracted(creux), QColor("#D80027"))
        etoile = []
        for k in range(10):
            ang = -math.pi / 2 + k * math.pi / 5
            r = 1.0 if k % 2 == 0 else 0.42
            etoile.append(
                (
                    1.6 + r * 1.15 * l / 22 * 1.6 * math.cos(ang) * 0.9,
                    r * 1.15 * l / 22 * 1.6 * math.sin(ang) * 0.9,
                )
            )
        remplir(poly(etoile), "#D80027")
        painter.restore()

    def barque(x, y, s, coque, bande, cabine, tente=None):
        """Barque de pêche en bois, vue de profil, proue à gauche."""
        painter.save()
        painter.translate(x, y)
        painter.scale(s, s)
        disque(0, 2.6, 15, 1.1, QColor(10, 60, 90, 120))
        remplir(
            forme((-14, -3.6), (13, -3.6), (11, 2.0), (-10, 2.0), (-14.6, -1)),
            "#F6F0E2",
        )
        remplir(forme((-14.4, -0.6), (-10, 2.0), (11, 2.0), (12.2, -0.6)), coque)
        remplir(poly([(-14.6, -1.0), (12.4, -1.0), (12.2, -0.1), (-14.4, -0.1)]), bande)
        remplir(
            forme((-17, -5.4), (-14.2, -3.6), (-14.2, -1), (-15.6, -3.4)), "#F6F0E2"
        )
        remplir(poly([(-2, -3.6), (-2, -8.6), (5.6, -8.6), (6.6, -3.6)]), cabine)
        remplir(poly([(-1, -5.6), (-1, -7.6), (1.4, -7.6), (1.4, -5.6)]), "#7FB6D2")
        remplir(poly([(2.6, -5.6), (2.6, -7.6), (4.8, -7.6), (4.8, -5.6)]), "#7FB6D2")
        remplir(poly([(-3, -8.6), (6.6, -8.6), (6.8, -9.4), (-3.2, -9.4)]), "#8A5A38")
        if tente:
            trait((-12, -3.6), (-12, -8.4), "#6B4E36", 0.4)
            trait((-6.4, -3.6), (-6.4, -8.4), "#6B4E36", 0.4)
            remplir(poly([(-13, -8.4), (-5.4, -8.4), (-6.4, -10), (-12, -10)]), tente)
        trait((1.4, -9.4), (1.4, -15), "#6B4E36", 0.5)
        disque(-14, -2.4, 0.5, 0.5, "#E88B2E")
        disque(-8, -2.4, 0.5, 0.5, "#E88B2E")
        painter.restore()

    def navire_antique(x, y, s):
        """Réplique du navire grec de Kyrenia : coque ronde et voile carrée."""
        painter.save()
        painter.translate(x, y)
        painter.scale(s, s)
        disque(0, 2.8, 17, 1.1, QColor(10, 60, 90, 120))
        remplir(
            forme(
                (-17, -8),
                (-15, -3.4),
                (-11, 1.8),
                (-3, 2.8, 8, 2.6),
                (14, 2, 17.6, -3.4),
                (18.6, -6, 19, -9),
                (16, -7),
                (0, -4.6, -14, -6.6),
            ),
            degrade(-9, 3, "#9A6638", "#5E3A22", "#2E1A10"),
        )
        trait((-17, -8), (14, -4.6), "#D3A252", 0.7)
        courbe((-16.5, -8), (-18.5, -10.4), (-16.4, -12.6), "#5E3A22", 0.9)
        courbe((19, -9), (20.2, -11), (18.6, -13), "#5E3A22", 0.9)
        trait((1, -5), (1, -28), "#5A3A22", 0.9)
        trait((-10, -26), (12, -26), "#5A3A22", 0.7)
        remplir(
            poly([(-10, -26), (12, -26), (13.4, -9), (-11.4, -9)]),
            degrade_x(-11, 13, "#FFF6DC", "#F0DEB0", "#D9C28E"),
        )
        for xx in (-5, 1, 7):
            trait((xx, -26), (xx + (xx - 1) * 0.12, -9), QColor(150, 120, 70, 120), 0.2)
        painter.restore()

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

    # --------------------------------------------- décor réfléchi dans le port
    def decor(avec_flou=False):
        """Minaret, maisons du quai et fort : dessinés deux fois (reflet)."""
        rr = random.Random(1707)

        # Minaret blanc derrière les maisons
        remplir(
            poly([(24.2, 46), (24.4, 21), (26.4, 21), (26.6, 46)]),
            degrade_x(24, 27, "#FFFFFF", "#DDD8D4"),
        )
        remplir(poly([(23.4, 27.6), (27.4, 27.6), (27.2, 29), (23.6, 29)]), "#E9E3DA")
        remplir(poly([(24.2, 21), (25.4, 14.4), (26.6, 21)]), "#7C8AA0")
        disque(25.4, 13.6, 0.4, 0.4, "#D9B25A")
        disque(25.4, 24.6, 0.45, 0.8, "#3A3C4E")

        # Cyprès sombres entre les maisons
        for x, h in ((18.6, 12), (43.4, 10)):
            remplir(
                forme(
                    (x - 1.1, 40),
                    (x - 1.4, 40 - h * 0.6, x, 40 - h),
                    (x + 1.4, 40 - h * 0.6, x + 1.1, 40),
                ),
                "#2A4A2E",
            )

        # Maisons du quai, du fond vers l'avant, avec arcades au rez-de-chaussée
        for x0, x1, haut, toit, couleur in (
            (6, 19, 34, "gable", "#E7D3AE"),
            (19, 31, 41, "flat", "#F3EADA"),
            (31, 43, 37, "gable", "#DDB98A"),
            (43, 50, 43, "flat", "#F6F0E4"),
        ):
            base = 62
            remplir(
                poly([(x0, base), (x0, haut), (x1, haut), (x1, base)]),
                degrade_x(x0, x1, couleur, QColor(couleur).darker(112).name()),
            )
            if toit == "gable":
                remplir(
                    poly(
                        [
                            (x0 - 0.8, haut + 0.4),
                            ((x0 + x1) / 2, haut - 5),
                            (x1 + 0.8, haut + 0.4),
                        ]
                    ),
                    degrade_x(x0, x1, "#C8663C", "#9E4A2E"),
                )
                for k in range(4):
                    y = haut - 4 + k * 1.2
                    trait(
                        (x0 + 1 + k * 0.8, y),
                        (x1 - 1 - k * 0.8, y),
                        QColor(80, 30, 20, 70),
                        0.2,
                    )
            else:
                painter.fillRect(
                    QRectF(x0 - 0.4, haut - 0.8, x1 - x0 + 0.8, 1.2), QColor("#B9A98A")
                )
            # Arcades du rez-de-chaussée
            n = max(2, int((x1 - x0) / 4.2))
            for k in range(n):
                ax = x0 + 0.9 + k * (x1 - x0 - 1.8) / n
                aw = (x1 - x0 - 1.8) / n - 0.8
                remplir(
                    forme(
                        (ax, base),
                        (ax, base - 5.4),
                        (ax + aw / 2, base - 8.4),
                        (ax + aw, base - 5.4),
                        (ax + aw, base),
                    ),
                    "#6A4A34",
                )
                remplir(
                    forme(
                        (ax + 0.3, base),
                        (ax + 0.3, base - 5.2),
                        (ax + aw / 2, base - 7.6),
                        (ax + aw - 0.3, base - 5.2),
                        (ax + aw - 0.3, base),
                    ),
                    degrade(base - 8, base, "#3E2A22", "#7A5236"),
                )
            # Fenêtres à volets
            n2 = max(2, int((x1 - x0) / 3.6))
            for k in range(n2):
                wx = x0 + 1.3 + k * (x1 - x0 - 2.0) / n2
                for wy in (base - 17, base - 26):
                    if wy < haut + 2:
                        continue
                    painter.fillRect(QRectF(wx, wy, 1.6, 3.4), QColor("#3E5A74"))
                    painter.fillRect(QRectF(wx - 0.9, wy, 0.8, 3.4), QColor("#6C8E6A"))
                    painter.fillRect(QRectF(wx + 1.7, wy, 0.8, 3.4), QColor("#6C8E6A"))
            trait((x0, base - 9.4), (x1, base - 9.4), QColor(120, 90, 60, 120), 0.3)

        # Fort de Kyrenia : donjon et chapelle en arrière-plan
        remplir(
            poly([(63, 36), (63, 24.6), (75.4, 24.6), (75.4, 36)]),
            degrade_x(63, 75.4, "#E8CB98", "#C8A774"),
        )
        creneaux(63, 75.4, 24.6, 1.5, 2.6, "#E3C591", "#B79565")
        for x in (65.6, 69.4, 72.8):
            remplir(
                forme(
                    (x, 32.4),
                    (x, 29.6),
                    (x + 0.8, 28.4),
                    (x + 1.6, 29.6),
                    (x + 1.6, 32.4),
                ),
                "#3E3A46",
            )
        remplir(
            forme((83, 36), (83, 31), (85.6, 27), (88.2, 31), (88.2, 36)), "#D6B47E"
        )
        remplir(forme((83.4, 31), (85.6, 26.6), (87.8, 31)), "#B36B48")
        disque(85.6, 26.2, 0.4, 0.4, "#6A4A34")

        # Courtine principale, avec tour ronde à gauche, porte, et tour à droite
        remplir(
            poly([(56, 60.6), (56, 37), (96, 37), (96, 60.6)]),
            degrade_x(56, 96, "#EBCF9C", "#D5B27E", "#A98655"),
        )
        painter.save()
        painter.setClipRect(QRectF(56, 37, 40, 24))
        for k in range(1, 8):
            y = 37 + k * 3.1
            trait((56, y), (96, y), QColor(120, 90, 50, 70), 0.2)
            x = 56 + (1.6 if k % 2 else 0.0)
            while x < 96:
                trait((x, y), (x, y + 3.1), QColor(120, 90, 50, 55), 0.15)
                x += 3.2
        for _ in range(26):
            x, y = rr.uniform(57, 95), rr.uniform(40, 59)
            disque(
                x,
                y,
                rr.uniform(0.6, 1.4),
                rr.uniform(0.4, 0.9),
                QColor(150, 115, 70, 55),
            )
        painter.restore()
        # Mâchicoulis et créneaux
        painter.fillRect(QRectF(56, 37, 40, 1.4), QColor("#B99565"))
        x = 56.6
        while x < 96:
            remplir(poly([(x, 38.4), (x + 1.0, 38.4), (x + 0.5, 40)]), "#8E6D44")
            x += 1.8
        creneaux(56, 96, 37, 2.4, 3.2, "#E6C896", "#B18E5E")
        # Fenêtres et meurtrières
        for x in (68.4, 90.6):
            remplir(poly([(x, 52), (x, 45), (x + 0.8, 45), (x + 0.8, 52)]), "#2E2A34")
        remplir(
            forme((86, 50), (86, 46.4), (87.2, 44.8), (88.4, 46.4), (88.4, 50)),
            "#2E2A34",
        )
        # Tour de la porte, carrée, et sa grande arche
        remplir(
            poly([(74, 60.6), (74, 29), (83.6, 29), (83.6, 60.6)]),
            degrade_x(74, 83.6, "#F1D8A6", "#D9B884", "#A98655"),
        )
        painter.save()
        painter.setClipRect(QRectF(74, 29, 9.6, 32))
        for k in range(1, 11):
            y = 29 + k * 3.1
            trait((74, y), (83.6, y), QColor(120, 90, 50, 80), 0.2)
        painter.restore()
        painter.fillRect(QRectF(73.4, 29, 10.8, 1.4), QColor("#B99565"))
        creneaux(73.4, 84.2, 29, 2.4, 2.8, "#E6C896", "#B18E5E")
        remplir(
            forme((76.4, 60.6), (76.4, 52), (78.8, 48.2), (81.2, 52), (81.2, 60.6)),
            "#2A2230",
        )
        remplir(
            forme((77, 60.6), (77, 52.4), (78.8, 49.2), (80.6, 52.4), (80.6, 60.6)),
            degrade(49, 61, "#6A4A34", "#33281F"),
        )
        for k in range(5):
            trait(
                (77.4 + k * 0.8, 50.6),
                (77.4 + k * 0.8, 60.4),
                QColor(20, 14, 18, 160),
                0.2,
            )
        for y in (35, 41):
            remplir(
                poly([(78.4, y + 3), (78.4, y), (79.2, y), (79.2, y + 3)]), "#2E2A34"
            )
        # Grosse tour ronde de gauche
        cx, r = 57.8, 6.6
        remplir(
            forme((cx - r, 60.8), (cx - r, 30.6), (cx + r, 30.6), (cx + r, 60.8)),
            degrade_x(cx - r, cx + r, "#F3DCAA", "#DDBB86", "#B08C58", "#8C6C44"),
        )
        for k in range(1, 9):
            y = 30.6 + k * 3.4
            courbe(
                (cx - r, y), (cx, y + 1.0), (cx + r, y), QColor(120, 90, 50, 80), 0.22
            )
        painter.fillRect(
            QRectF(cx - r - 0.7, 30.6, 2 * r + 1.4, 1.5), QColor("#BC9868")
        )
        x = cx - r - 0.4
        while x < cx + r + 0.4:
            remplir(poly([(x, 32.1), (x + 1.0, 32.1), (x + 0.5, 33.7)]), "#8E6D44")
            x += 1.7
        creneaux(cx - r - 0.7, cx + r + 0.7, 30.6, 2.5, 2.9, "#E6C896", "#B18E5E")
        remplir(
            poly([(cx - 1.2, 46), (cx - 1.2, 40), (cx - 0.4, 40), (cx - 0.4, 46)]),
            "#2E2A34",
        )
        remplir(
            poly([(cx + 2.0, 50), (cx + 2.0, 44), (cx + 2.8, 44), (cx + 2.8, 50)]),
            "#2E2A34",
        )
        # Tour ronde de droite, plus petite
        cx2, r2 = 94.4, 4.6
        remplir(
            forme((cx2 - r2, 60.8), (cx2 - r2, 33), (cx2 + r2, 33), (cx2 + r2, 60.8)),
            degrade_x(cx2 - r2, cx2 + r2, "#E9CFA0", "#C8A574", "#8C6C44"),
        )
        painter.fillRect(QRectF(cx2 - r2 - 0.5, 33, 2 * r2 + 1, 1.3), QColor("#BC9868"))
        creneaux(cx2 - r2 - 0.5, cx2 + r2 + 0.5, 33, 2.2, 2.7, "#E0C190", "#A9885A")
        # Pied du fort : soubassement en pierre usé par l'eau
        remplir(
            poly([(50, 62), (50, 58.4), (100, 58.4), (100, 62)]),
            degrade(58, 62, "#9C8260", "#5E4A38"),
        )
        painter.fillRect(QRectF(50, 60.2, 50, 1.4), QColor(70, 90, 70, 90))
        # Rampe d'accès à l'entrée
        remplir(
            poly([(74.4, 62.4), (83, 62.4), (84.6, 66), (73, 66)]),
            degrade(62, 66, "#C9B186", "#9A8260"),
        )
        for k in range(4):
            trait(
                (74 + k * 0.4, 63 + k * 0.9),
                (83.6 - k * 0.4, 63 + k * 0.9),
                QColor(90, 70, 40, 110),
                0.2,
            )

    painter.save()

    try:

        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        # 1.1 -- Ciel d'une belle journée de Méditerranée ----------------------
        painter.fillRect(
            QRectF(0, 0, 100, 100),
            degrade(0, 56, "#3F97E0", "#8FCBEF", "#D8EEF2", "#FFF3D8"),
        )
        halo(14, 10, 22, "#FFF6D0", 170)
        disque(14, 10, 3.6, 3.6, "#FFFBEA")
        for x, y, w in ((48, 8, 22), (70, 18, 26), (6, 26, 16)):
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
        for x, y, e in ((30, 14, 1.0), (37, 10, 0.75), (24, 10, 0.7)):
            courbe((x - 2 * e, y), (x - 1 * e, y - 1.3 * e), (x, y), "#55606A", 0.4)
            courbe((x, y), (x + 1 * e, y - 1.3 * e), (x + 2 * e, y), "#55606A", 0.4)

        # 1.2 -- Chaîne du Beşparmak (« cinq doigts ») -------------------------
        massif = [
            (0, 42),
            (6, 35),
            (11, 30),
            (16, 33),
            (21, 24),
            (25, 29),
            (30, 21),
            (34, 26),
            (38, 17),
            (42, 23),
            (47, 13),
            (51, 21),
            (56, 15),
            (60, 23),
            (65, 19),
            (70, 28),
            (78, 24),
            (86, 31),
            (94, 28),
            (100, 33),
            (100, 52),
            (0, 52),
        ]
        remplir(poly(massif), degrade_x(0, 100, "#7D8CAB", "#A8A3B8", "#E2C7AC"))
        painter.save()
        painter.setClipPath(poly(massif), Qt.ClipOperation.IntersectClip)
        for _ in range(48):
            x = hasard.uniform(2, 98)
            y0 = hasard.uniform(18, 34)
            trait(
                (x, y0),
                (x + hasard.uniform(-1.2, 1.2), y0 + hasard.uniform(6, 16)),
                QColor(52, 56, 90, 80),
                hasard.uniform(0.3, 0.7),
            )
            trait(
                (x + 0.6, y0),
                (x + 0.6 + hasard.uniform(-1, 1), y0 + hasard.uniform(5, 12)),
                QColor(255, 235, 200, 60),
                0.25,
            )
        painter.restore()
        remplir(
            forme((0, 52), (0, 43), (25, 43, 50, 44), (75, 44, 100, 42), (100, 52)),
            degrade(42, 52, "#8FA070", "#6E8658"),
        )
        for _ in range(70):
            x, y = hasard.uniform(0, 100), hasard.uniform(43.4, 50.4)
            disque(
                x,
                y,
                hasard.uniform(0.5, 1.3),
                hasard.uniform(0.35, 0.7),
                hasard.choice(("#6C8450", "#89996A", "#A8A468", "#5C7646")),
            )
        for x, y in (
            (10, 46.4),
            (21, 45.4),
            (30, 46),
            (47, 46.6),
            (53, 46),
            (60, 45.4),
        ):
            painter.fillRect(QRectF(x, y, 1.6, 1.1), QColor("#F4EDE0"))
            remplir(poly([(x - 0.2, y), (x + 0.8, y - 0.8), (x + 1.8, y)]), "#B85C3A")

        # 1.3 -- Le vieux port : eau turquoise et reflets ----------------------
        eau = poly([(0, 67), (48, 64), (50, 60), (100, 60), (100, 100), (0, 100)])
        remplir(eau, degrade(60, 100, "#8FDCDB", "#38B2C6", "#1B82AA", "#126590"))
        painter.save()
        painter.setClipPath(eau, Qt.ClipOperation.IntersectClip)
        painter.translate(0, 62)
        painter.scale(1, -0.55)
        painter.translate(0, -62)
        painter.setOpacity(0.45)
        decor()
        painter.restore()
        painter.save()
        painter.setClipPath(eau, Qt.ClipOperation.IntersectClip)
        voile = QLinearGradient(0, 60, 0, 88)
        voile.setColorAt(0, QColor(120, 210, 220, 30))
        voile.setColorAt(1, QColor(20, 110, 160, 150))
        painter.fillRect(QRectF(0, 60, 100, 40), voile)
        y, pas = 62.2, 0.9
        while y < 100:
            for _ in range(6):
                x = hasard.uniform(-8, 100)
                trait(
                    (x, y),
                    (x + hasard.uniform(4, 14), y),
                    QColor(18, 96, 140, 100),
                    0.25 + (y - 60) * 0.008,
                )
            for _ in range(3):
                x = hasard.uniform(0, 100)
                trait(
                    (x, y + 0.3),
                    (x + hasard.uniform(1.5, 5), y + 0.3),
                    QColor(255, 255, 255, 150),
                    0.22,
                )
            y += pas
            pas *= 1.06
        painter.restore()

        # 1.4 -- Les maisons, le minaret et le fort de Kyrenia -----------------
        decor()

        # Drapeau sur la tour de la porte
        trait((78.8, 28.4), (78.8, 17.6), "#6A5A4A", 0.5)
        disque(78.8, 17.4, 0.6, 0.6, "#D9B25A")
        drapeau(79.4, 18.2, 11, 7.4)

        # 1.5 -- Promenade du quai, parasols et palmiers -----------------------
        quai = poly([(0, 62), (46, 62), (49, 64.4), (0, 68)])
        remplir(quai, degrade(62, 68, "#E5D2AC", "#C8AE84"))
        painter.save()
        painter.setClipPath(quai, Qt.ClipOperation.IntersectClip)
        for k in range(0, 50, 5):
            trait((k, 62), (k - 4, 68), QColor(120, 90, 60, 90), 0.2)
        painter.restore()
        trait((0, 68), (49, 64.4), "#9A8260", 0.5)
        for x, y, c in (
            (12, 64.4, "#E8761E"),
            (24, 63.8, "#F2F2F2"),
            (36, 63.4, "#E8761E"),
            (46, 63, "#F2F2F2"),
        ):
            trait((x, y), (x, y - 5.6), "#6A5A4A", 0.3)
            remplir(forme((x - 3.4, y - 5.2), (x, y - 8.4), (x + 3.4, y - 5.2)), c)
            for k in (-1.7, 0, 1.7):
                trait(
                    (x + k, y - 5.4), (x + k * 0.5, y - 7.6), QColor(0, 0, 0, 50), 0.2
                )
            disque(x - 1.4, y + 0.6, 1.1, 0.4, "#6A4A34")
            disque(x + 1.6, y + 0.6, 1.1, 0.4, "#6A4A34")
        palmier(3, 70, 8, 30, 1.2)
        palmier(54, 68, 49, 36, 0.8)

        # 1.6 -- Bateaux au mouillage ------------------------------------------
        navire_antique(38, 77, 0.78)
        barque(76, 74, 0.55, "#2E5E8C", "#E8761E", "#F6F0E2")
        barque(24, 88, 1.25, "#1E4E86", "#E8761E", "#F6E7B4", tente="#E8761E")
        barque(66, 93, 1.45, "#B93A2E", "#F4D14A", "#F6F0E2")
        # Défenses et cordages vers le quai
        trait((14, 83), (4, 69), "#7A6A4A", 0.3)
        trait((36, 88), (46, 70), "#7A6A4A", 0.3)

        # 1.7 -- Mouettes sur les bastingages ----------------------------------
        for x, y in ((8, 86.4), (72.4, 91.4)):
            disque(x, y, 0.8, 0.6, "#FFFFFF")
            disque(x - 0.5, y - 0.6, 0.4, 0.35, "#FFFFFF")
            trait((x - 0.8, y - 0.6), (x - 1.3, y - 0.5), "#E8A33A", 0.2)

    finally:
        painter.restore()
