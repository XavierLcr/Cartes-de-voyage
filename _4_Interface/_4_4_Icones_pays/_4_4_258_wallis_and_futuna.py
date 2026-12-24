################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.258 – Wallis-et-Futuna                                                            #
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


def draw_wallis_and_futuna_icon(
    painter: QPainter,
    centre: QPointF,
    taille: float,
    avec_ciel: bool = True,
):
    """
    Dessine Wallis-et-Futuna dans une zone locale de 100 x 100.

    Après-midi à Mata-Utu : la cathédrale de pierre et sa croix de Malte face
    au lagon, un motu et le récif, au loin les reliefs de Futuna, puis un
    plat à kava (tanoa) sur un tapa, des cocotiers et des frangipaniers.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 500))
    HORIZON = 52.0

    # 1.1 -- Outils de dessin --------------------------------------------------

    def nombre(n):
        """Nombre d'éléments de texture, adapté à la taille."""
        return max(6, int(n * densite))

    def rgba(couleur, alpha=255):
        q = QColor(couleur)
        q.setAlpha(max(0, min(255, int(alpha))))
        return q

    def melanger(c1, c2, t):
        a, b = QColor(c1), QColor(c2)
        t = max(0.0, min(1.0, t))
        return QColor(
            *(
                int(u + (v - u) * t)
                for u, v in (
                    (a.red(), b.red()),
                    (a.green(), b.green()),
                    (a.blue(), b.blue()),
                )
            )
        )

    def degrade(x1, y1, x2, y2, *arrets):
        g = QLinearGradient(x1, y1, x2, y2)
        for position, couleur in arrets:
            g.setColorAt(
                position, rgba(couleur) if isinstance(couleur, str) else couleur
            )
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

    def arc(x1, y1, cx, cy, x2, y2):
        path = QPainterPath(QPointF(x1, y1))
        path.quadTo(QPointF(cx, cy), QPointF(x2, y2))
        return path

    def poly(points, ferme=True):
        path = QPainterPath(QPointF(*points[0]))
        for point in points[1:]:
            path.lineTo(*point)
        if ferme:
            path.closeSubpath()
        return path

    def forme(depart, *segments):
        path = QPainterPath(QPointF(*depart))
        for segment in segments:
            path.cubicTo(*segment)
        path.closeSubpath()
        return path

    def ovale(x, y, rx, ry, couleur):
        path = QPainterPath()
        path.addEllipse(QPointF(x, y), rx, ry)
        remplir(path, couleur)

    def lueur(x, y, rx, ry, couleur, alpha):
        """Tache de lumière ou de fumée aux bords fondus."""
        painter.save()
        painter.translate(x, y)
        painter.scale(rx, ry)
        g = QRadialGradient(QPointF(0, 0), 1)
        g.setColorAt(0, rgba(couleur, alpha))
        g.setColorAt(0.55, rgba(couleur, alpha * 0.65))
        g.setColorAt(1, rgba(couleur, 0))
        ovale(0, 0, 1, 1, g)
        painter.restore()

    def crete(points, rugosite, graine, niveaux=5):
        """Affine une ligne de relief par déplacements successifs des milieux."""
        alea = random.Random(graine)
        for _ in range(niveaux):
            nouveaux = [points[0]]
            for (x1, y1), (x2, y2) in zip(points, points[1:]):
                nouveaux.append(
                    ((x1 + x2) / 2, (y1 + y2) / 2 + alea.uniform(-rugosite, rugosite))
                )
                nouveaux.append((x2, y2))
            points, rugosite = nouveaux, rugosite * 0.55
        return points

    def vegetation(ligne_haute, bas, couleur, graine, rayon, quantite):
        """Masse végétale : un fond plein hérissé de petites feuilles."""
        alea = random.Random(graine)
        fond = poly(ligne_haute + [(ligne_haute[-1][0], bas), (ligne_haute[0][0], bas)])
        remplir(fond, couleur)
        for _ in range(nombre(quantite)):
            x, y = alea.choice(ligne_haute)
            x += alea.uniform(-1.2, 1.2)
            y += alea.uniform(-rayon * 0.4, rayon)
            painter.save()
            painter.translate(x, y)
            painter.rotate(alea.uniform(-70, 70))
            ovale(
                0,
                0,
                rayon * alea.uniform(0.25, 0.5),
                rayon * alea.uniform(0.6, 1.2),
                couleur,
            )
            painter.restore()

    # 1.2 -- Ciel et cumulus --------------------------------------------------

    def cumulus(cx, base, largeur, hauteur, graine):
        """Nuage à base plate, modelé par des touches claires et ombrées."""
        alea = random.Random(graine)
        touches = []
        for _ in range(nombre(150)):
            u = alea.uniform(-1, 1)
            sommet = hauteur * (1 - u * u) * (0.75 + 0.25 * math.sin(u * 9 + graine))
            v = alea.random()
            r = (0.12 + 0.2 * (1 - v)) * hauteur + 0.5
            touches.append((cx + u * largeur / 2, base - v * sommet, r, v))
        for x, y, r, v in sorted(touches, key=lambda t: t[3]):
            lueur(x, y, r, r * 0.8, melanger("#A9BFD6", "#FFF4E2", v * 1.3), 215)
            if v > 0.55:
                lueur(x - r * 0.25, y - r * 0.25, r * 0.55, r * 0.45, "#FFFFFF", 170)

    def ciel():
        if not avec_ciel:
            painter.fillRect(QRectF(0, 0, 100, HORIZON), QColor("#6E9BA3"))
            return
        painter.fillRect(
            QRectF(0, 0, 100, HORIZON),
            QBrush(
                degrade(
                    0,
                    0,
                    0,
                    HORIZON,
                    (0.0, "#1565A8"),
                    (0.45, "#3F93CB"),
                    (0.8, "#93C9DF"),
                    (1.0, "#F4E3C4"),
                )
            ),
        )
        lueur(2, 30, 45, 34, "#FFF0C8", 120)
        cumulus(17, 49, 36, 13, 3)
        cumulus(45, 50.5, 26, 6, 4)
        cumulus(86, 31, 40, 17, 5)
        cumulus(54, 12, 17, 4, 6)

    # 1.3 -- Lagon, récif, motu et Futuna --------------------------------------

    def lagon():
        relief = crete(
            [(-2, 50.5), (5, 46), (10, 48), (16, 43.5), (23, 49), (32, HORIZON)],
            1.1,
            12,
        )
        remplir(poly(relief + [(-2, HORIZON)]), rgba("#557FA0", 215))

        remplir(
            poly([(-2, HORIZON), (102, HORIZON), (102, 86), (-2, 86)]),
            degrade(
                0,
                HORIZON,
                0,
                76,
                (0.0, "#0F5C8C"),
                (0.12, "#12779B"),
                (0.35, "#22B4B0"),
                (0.7, "#78D9C4"),
                (1.0, "#D9E8C2"),
            ),
        )
        alea = random.Random(21)
        # Patates de corail sous l'eau claire.
        for _ in range(nombre(110)):
            x, y = alea.uniform(-2, 60), alea.uniform(57, 72)
            r = alea.uniform(0.5, 2.6)
            lueur(x, y, r, r * 0.3, alea.choice(("#0B6473", "#177F7A", "#3E7C5C")), 130)
        # Écume sur la barrière de corail.
        for _ in range(nombre(320)):
            x = alea.uniform(-2, 102)
            y = 53.4 + 0.3 * math.sin(x * 0.19) + alea.gauss(0, 0.22)
            ovale(
                x,
                y,
                alea.uniform(0.2, 1.1),
                alea.uniform(0.08, 0.24),
                rgba("#FFFFFF", alea.randint(120, 240)),
            )
        # Scintillements et rides.
        for _ in range(nombre(520)):
            prof = alea.random()
            y = 54.5 + prof * 20
            x = alea.uniform(-3, 103)
            l = 0.4 + prof * 2.6
            trait(
                arc(x - l, y, x, y - 0.3 * prof, x + l, y),
                rgba(
                    alea.choice(("#E9FFF4", "#BDF0E2", "#0A6A86")),
                    alea.randint(60, 160),
                ),
                0.1 + prof * 0.2,
            )

    def motu():
        remplir(
            forme(
                (1, 59.6), (6, 58.2, 20, 58.2, 27, 59.6), (20, 60.8, 8, 60.8, 1, 59.6)
            ),
            "#F4DDA8",
        )
        for pied, tete_, g in (
            ((9, 59), (7.5, 51.5), 201),
            ((13, 59), (14.5, 50), 211),
            ((18, 59.2), (21, 52.5), 221),
        ):
            cocotier(pied, tete_, 0.38, "#1F5B45", "#4E9060", g)
        vegetation(
            crete([(4, 59), (9, 57.2), (15, 57.8), (21, 57), (25, 59.2)], 0.5, 23, 4),
            59.6,
            "#1D5440",
            24,
            0.6,
            90,
        )
        for _ in range(3 if detail else 1):
            ligne(
                5 + _ * 7,
                61.5 + _ * 0.5,
                12 + _ * 7,
                61.5 + _ * 0.5,
                rgba("#1F5B45", 90),
                0.4,
            )

    # 1.4 -- Palmes et cocotiers -----------------------------------------------

    def palme(x, y, fx, fy, couleur, reflet, graine):
        """Une palme : rachis courbe et folioles effilées qui retombent."""
        alea = random.Random(graine)
        longueur = math.hypot(fx - x, fy - y)
        rachis = arc(x, y, x + (fx - x) * 0.5, min(y, fy) - longueur * 0.28, fx, fy)
        n = 34 if detail else 12
        for i in range(2, n):
            t = i / n
            p, q = rachis.pointAtPercent(t), rachis.pointAtPercent(min(1, t + 0.02))
            angle = math.atan2(q.y() - p.y(), q.x() - p.x())
            l = (
                longueur
                * 0.34
                * math.sin(math.pi * (0.12 + 0.82 * t))
                * alea.uniform(0.8, 1.15)
            )
            for s in (-1, 1):
                a = angle + s * 0.95
                bx = p.x() + math.cos(a) * l
                by = p.y() + math.sin(a) * l * 0.6 + l * 0.55
                mx = p.x() + math.cos(a) * l * 0.6
                my = p.y() + math.sin(a) * l * 0.45
                larg = longueur * 0.018
                feuille = QPainterPath(p)
                feuille.quadTo(mx, my - larg, bx, by)
                feuille.quadTo(
                    mx,
                    my + larg,
                    p.x() + math.cos(angle) * larg * 2,
                    p.y() + math.sin(angle) * larg * 2,
                )
                remplir(feuille, reflet if s < 0 and i % 4 == 0 else couleur)
        trait(rachis, couleur, longueur * 0.035)

    def cocotier(pied, tete_, epaisseur, couleur, reflet, graine):
        (px, py), (hx, hy) = pied, tete_
        mx, my = px + (hx - px) * 0.05, (py + hy) / 2
        axe = arc(px, py, mx + (px - hx) * 0.35, my, hx, hy)
        n = 60
        gauche, droite = [], []
        for i in range(n + 1):
            p = axe.pointAtPercent(i / n)
            d = epaisseur * (1 - 0.55 * i / n)
            gauche.append((p.x() - d, p.y()))
            droite.append((p.x() + d, p.y()))
        remplir(poly(gauche + droite[::-1]), couleur)
        if detail:
            alea = random.Random(graine)
            for i in range(1, n, 2):
                (x1, y1), (x2, _) = gauche[i], droite[i]
                trait(
                    arc(x1, y1, (x1 + x2) / 2, y1 + 0.7, x2, y1 - 0.2),
                    rgba("#04060C", 190),
                    0.22,
                )
                trait(
                    arc(x1 + 0.1, y1 - 0.4, x1 + 0.6, y1, x1 + (x2 - x1) * 0.4, y1),
                    rgba("#D0764E", alea.randint(90, 180)),
                    0.2,
                )

        portee = epaisseur * 8.5
        for k, (dx, dy) in enumerate(
            (
                (-1.0, 0.25),
                (1.0, 0.3),
                (-0.95, -0.35),
                (0.95, -0.3),
                (-0.55, -0.75),
                (0.5, -0.8),
                (0.0, -0.9),
                (-0.55, 0.6),
                (0.6, 0.65),
            )
        ):
            palme(
                hx, hy, hx + dx * portee, hy + dy * portee, couleur, reflet, graine + k
            )
        for dx, dy in ((-1.2, 1.0), (0.9, 1.4), (0.0, 2.0)):
            ovale(
                hx + dx * epaisseur * 0.7,
                hy + dy * epaisseur * 0.7,
                epaisseur * 0.55,
                epaisseur * 0.65,
                couleur,
            )

    # 1.5 -- Rivage et pelouse -------------------------------------------------

    def rivage():
        vegetation(
            crete(
                [(27, 72), (34, 66), (43, 64), (60, 66), (78, 62), (90, 58), (104, 55)],
                1.6,
                61,
                5,
            ),
            77,
            "#17493A",
            62,
            1.4,
            650,
        )
        vegetation(
            crete(
                [(30, 73), (40, 70), (58, 72), (76, 68), (90, 66), (104, 63)],
                1.0,
                63,
                5,
            ),
            78,
            "#1F6043",
            64,
            1.0,
            380,
        )

    def pelouse():
        sable = forme(
            (-2, 78),
            (14, 74, 28, 72.5, 45, 74.5),
            (65, 76, 85, 73, 102, 72),
            (102, 80, 102, 92, 102, 102),
            (60, 102, 30, 102, -2, 102),
        )
        remplir(sable, "#F1D7A2")
        herbe = forme(
            (-2, 81),
            (14, 78, 28, 74, 45, 76),
            (65, 78, 85, 75, 102, 74),
            (102, 82, 102, 92, 102, 102),
            (60, 102, 30, 102, -2, 102),
        )
        remplir(
            herbe,
            degrade(
                0, 74, 0, 100, (0.0, "#8DAA45"), (0.4, "#557F32"), (1.0, "#1F4426")
            ),
        )
        # Allée de corail concassé vers le portail.
        allee = poly([(59.5, 79), (64.5, 79), (78, 102), (50, 102)])
        remplir(allee, degrade(0, 79, 0, 100, (0.0, "#EAD7AE"), (1.0, "#AE9472")))
        alea = random.Random(65)
        for _ in range(nombre(1100)):
            x, y = alea.uniform(-1, 101), 76 + alea.random() * 25
            if allee.contains(QPointF(x, y)):
                ovale(x, y, 0.3, 0.16, rgba(alea.choice(("#FFF3D6", "#8A7159")), 170))
            elif herbe.contains(QPointF(x, y)):
                h = 0.4 + (y - 74) * 0.055
                ligne(
                    x,
                    y,
                    x + alea.uniform(-0.4, 0.4),
                    y - h,
                    rgba(alea.choice(("#C6D36A", "#2F5A2A", "#7DA23D")), 190),
                    0.16,
                )
        lueur(68, 80.5, 30, 3.2, "#102A18", 150)

    # 1.6 -- Cathédrale de Mata-Utu --------------------------------------------

    def maconnerie(contour, graine, assombrir=0.0):
        """Blocs de pierre volcanique aux joints blanchis, taillés un par un."""
        zone = contour.boundingRect()
        alea = random.Random(graine)
        painter.save()
        painter.setClipPath(contour, Qt.ClipOperation.IntersectClip)
        remplir(contour, melanger("#E8E0CF", "#6C6670", assombrir))
        y, rang = zone.top(), 0
        while y < zone.bottom():
            x = zone.left() - (1.1 if rang % 2 else 0)
            while x < zone.right():
                l = alea.uniform(1.7, 3.1)
                pierre = melanger(
                    alea.choice(("#5D5553", "#6F6460", "#4D474B", "#7A6A5E")),
                    "#232030",
                    assombrir,
                )
                bloc = QPainterPath()
                bloc.addRoundedRect(
                    QRectF(x + 0.11, y + 0.11, l - 0.22, 1.28), 0.3, 0.3
                )
                remplir(bloc, pierre)
                if detail:
                    ligne(
                        x + 0.4,
                        y + 0.3,
                        x + l - 0.5,
                        y + 0.3,
                        rgba("#D8C4A8", 80),
                        0.15,
                    )
                x += l
            y += 1.5
            rang += 1
        painter.restore()

    def baie(cx, y, l, h):
        """Baie en plein cintre : arc blanc, archivolte rouge et vitrail sombre."""

        def cintre(demi, haut, bas):
            p = QPainterPath(QPointF(cx - demi, bas))
            p.lineTo(cx - demi, haut + demi)
            p.arcTo(QRectF(cx - demi, haut, 2 * demi, 2 * demi), 180, -180)
            p.lineTo(cx + demi, bas)
            p.closeSubpath()
            return p

        d = l / 2
        remplir(cintre(d + 0.75, y - 0.75, y + h + 0.3), "#F6EEDC")
        remplir(cintre(d + 0.28, y - 0.28, y + h), "#A9342F")
        remplir(
            cintre(d, y, y + h),
            degrade(
                cx - d,
                y,
                cx + d,
                y + h,
                (0.0, "#10182C"),
                (0.6, "#2C4A68"),
                (1.0, "#14203A"),
            ),
        )
        ligne(cx, y + 0.3, cx, y + h, rgba("#D9CDB6", 180), 0.2)
        for k in (0.42, 0.7):
            ligne(cx - d, y + h * k, cx + d, y + h * k, rgba("#D9CDB6", 150), 0.16)

    def corniche(x, y, l):
        remplir(
            poly(
                [
                    (x - 0.8, y),
                    (x + l + 0.8, y),
                    (x + l + 0.8, y + 0.8),
                    (x - 0.8, y + 0.8),
                ]
            ),
            "#F4ECD9",
        )
        ligne(x - 0.5, y + 1.15, x + l + 0.5, y + 1.15, "#8F2C2A", 0.55)
        ligne(x - 0.3, y + 1.7, x + l + 0.3, y + 1.7, rgba("#17121C", 130), 0.45)

    def croix_de_malte(cx, cy, r, couleur):
        for i in range(4):
            painter.save()
            painter.translate(cx, cy)
            painter.rotate(i * 90)
            remplir(
                poly([(0, 0), (-r * 0.52, -r), (0, -r * 0.7), (r * 0.52, -r)]), couleur
            )
            painter.restore()

    def tour(x, graine):
        l, haut, base = 12.0, 36.0, 80.0
        face = poly([(x, haut), (x + l, haut), (x + l, base), (x, base)])
        maconnerie(face, graine)
        # Flanc en retrait, à l'ombre.
        flanc = poly(
            [
                (x + l, haut),
                (x + l + 2.6, haut + 1.4),
                (x + l + 2.6, base - 1),
                (x + l, base),
            ]
        )
        maconnerie(flanc, graine + 1, 0.55)
        remplir(
            face,
            degrade(
                x, 0, x + l, 0, (0.0, rgba("#FFE2AE", 80)), (1.0, rgba("#1A1430", 45))
            ),
        )
        # Chaînes d'angle blanches.
        for i in range(29):
            larg = 1.7 if i % 2 else 1.1
            for xx in (x, x + l - larg):
                remplir(
                    poly(
                        [
                            (xx, haut + i * 1.5 + 0.1),
                            (xx + larg, haut + i * 1.5 + 0.1),
                            (xx + larg, haut + i * 1.5 + 1.4),
                            (xx, haut + i * 1.5 + 1.4),
                        ]
                    ),
                    "#EFE6D2",
                )
        # Créneaux.
        for i in range(4):
            cx = x - 0.5 + i * 3.45
            merlon = poly(
                [(cx, haut - 3), (cx + 2.3, haut - 3), (cx + 2.3, haut), (cx, haut)]
            )
            maconnerie(merlon, graine + 2 + i)
            ligne(cx - 0.15, haut - 3.1, cx + 2.45, haut - 3.1, "#F4ECD9", 0.65)
        for y in (haut, 50.5, 66):
            corniche(x, y, l)
        baie(x + l / 2, 40.5, 4.2, 8)
        baie(x + l / 2, 55, 4.2, 8.5)
        baie(x + l / 2, 70.5, 3.2, 6.5)

    def cathedrale():
        # Nef centrale et pignon.
        nef = poly([(51, 80), (51, 52), (62, 43), (73, 52), (73, 80)])
        maconnerie(nef, 71, 0.08)
        lueur(52, 62, 4, 22, "#140F20", 130)
        trait(
            poly([(50.5, 52.3), (62, 42.8), (73.5, 52.3)], ferme=False), "#F4ECD9", 1.2
        )
        trait(
            poly([(51.5, 53.3), (62, 44.7), (72.5, 53.3)], ferme=False), "#8F2C2A", 0.55
        )
        ligne(62, 43, 62, 37.5, "#F4ECD9", 0.7)
        ligne(60.3, 39.3, 63.7, 39.3, "#F4ECD9", 0.7)

        # Insigne royal : croix de Malte entre les deux tours.
        ovale(62, 53.5, 4.5, 4.5, "#F6EEDC")
        croix_de_malte(62, 53.5, 3.8, "#B42B2B")
        corniche(51.5, 60, 21)
        for cx in (55.3, 68.7):
            baie(cx, 64, 2.6, 6)
        baie(62, 66.5, 6.6, 13.5)
        # Deux vantaux de bois sous l'imposte vitrée.
        porte = poly([(58.7, 70.5), (65.3, 70.5), (65.3, 80), (58.7, 80)])
        remplir(porte, degrade(58.7, 0, 65.3, 0, (0.0, "#8A5232"), (1.0, "#3E2016")))
        for i in range(1, 8):
            ligne(
                58.7 + i * 0.82, 70.7, 58.7 + i * 0.82, 79.8, rgba("#1E0E0A", 150), 0.14
            )
        ligne(62, 70.5, 62, 80, "#1E0E0A", 0.35)
        ligne(58.5, 70.4, 65.5, 70.4, "#F6EEDC", 0.55)
        for x in (61.3, 62.7):
            ovale(x, 75.5, 0.25, 0.25, "#E8C678")

        tour(39, 72)
        tour(73, 82)

        # Perron.
        for i, (demi, y) in enumerate(((6, 79.6), (7.2, 80.6))):
            remplir(
                poly(
                    [
                        (62 - demi, y),
                        (62 + demi, y),
                        (62 + demi + 0.6, y + 1),
                        (62 - demi - 0.6, y + 1),
                    ]
                ),
                "#E7D9BA" if i == 0 else "#C9B692",
            )

    # 1.7 -- Tapa et tanoa -----------------------------------------------------

    def tapa():
        etoffe = poly([(-4, 86), (37, 84), (46, 101), (-4, 103)])
        painter.save()
        painter.translate(0.8, 1.2)
        remplir(etoffe, rgba("#0C1C10", 110))
        painter.restore()
        remplir(etoffe, degrade(0, 84, 0, 102, (0.0, "#E7CC9C"), (1.0, "#B48A5C")))
        painter.save()
        painter.setClipPath(etoffe, Qt.ClipOperation.IntersectClip)
        alea = random.Random(91)
        for _ in range(nombre(600)):
            x, y = alea.uniform(-4, 46), alea.uniform(84, 103)
            ligne(
                x,
                y,
                x + alea.uniform(0.3, 1.8),
                y + alea.uniform(-0.2, 0.2),
                rgba(alea.choice(("#FFF0CE", "#8C6440")), 90),
                0.13,
            )
        # Bordures peintes : triangles bruns et noirs.
        for y, h in ((86.3, 2.4), (97.2, 3.0)):
            ligne(-4, y - 0.4, 46, y - 1.0, "#3A1E14", 0.45)
            for i in range(20):
                x = -4 + i * 2.6
                remplir(
                    poly([(x, y + h), (x + 1.3, y), (x + 2.6, y + h)]),
                    "#5A2C1A" if i % 2 else "#2A1710",
                )
            ligne(-4, y + h + 0.5, 46, y + h - 0.1, "#3A1E14", 0.45)
        painter.restore()

    def tanoa():
        lueur(19, 96, 17, 2.8, "#1A0D08", 180)
        # Pieds tournés.
        for x, y in ((8.5, 92), (13, 94), (25, 94), (29.5, 92)):
            remplir(
                forme(
                    (x - 1.4, y - 3),
                    (x - 1, y, x - 1.2, y + 2, x - 1.6, y + 3.2),
                    (x - 0.4, y + 3.8, x + 0.6, y + 3.8, x + 1.6, y + 3.2),
                    (x + 1.1, y + 2, x + 1, y, x + 1.4, y - 3),
                ),
                degrade(x - 1.5, 0, x + 1.5, 0, (0.0, "#8E5230"), (1.0, "#2E170F")),
            )
        cuve = forme(
            (3.5, 86),
            (4.5, 93, 11, 95.5, 19, 95.5),
            (27, 95.5, 33.5, 93, 34.5, 86),
            (26, 82, 12, 82, 3.5, 86),
        )
        remplir(
            cuve,
            degrade(
                3.5, 0, 34.5, 0, (0.0, "#B87444"), (0.35, "#8A4C2A"), (1.0, "#321A12")
            ),
        )
        painter.save()
        painter.setClipPath(cuve, Qt.ClipOperation.IntersectClip)
        alea = random.Random(92)
        for _ in range(nombre(70)):
            x, y = alea.uniform(2, 34), alea.uniform(86, 96)
            l = alea.uniform(3, 10)
            trait(
                arc(x, y, x + l / 2, y + alea.uniform(0.2, 1.4), x + l, y),
                rgba(alea.choice(("#2A130A", "#D99A62")), alea.randint(50, 130)),
                0.18,
            )
        painter.restore()
        # Lèvre polie, intérieur et kava.
        ovale(19, 86, 15.6, 3.9, "#C48352")
        ovale(19, 86.1, 14.2, 3.1, "#3B1E12")
        ovale(
            19,
            86.7,
            12.6,
            2.4,
            degrade(6, 0, 32, 0, (0.0, "#A99470"), (1.0, "#6E5B40")),
        )
        trait(arc(9, 86.6, 14, 84.9, 22, 85.3), rgba("#F3E6C4", 190), 0.35)
        trait(arc(5, 87.6, 19, 91.6, 30, 88.6), rgba("#F0C08A", 130), 0.3)

    # 1.8 -- Frangipaniers -----------------------------------------------------

    def frangipaniers():
        alea = random.Random(93)
        for x, y, angle, l in (
            (101, 101, -80, 17),
            (99, 101, -48, 15),
            (90, 103, -20, 13),
            (101, 92, -105, 12),
            (87, 103, -55, 11),
        ):
            painter.save()
            painter.translate(x, y)
            painter.rotate(angle)
            feuille = forme(
                (0, 0),
                (l * 0.3, -l * 0.25, l * 0.75, -l * 0.2, l, 0),
                (l * 0.75, l * 0.2, l * 0.3, l * 0.25, 0, 0),
            )
            remplir(
                feuille,
                degrade(
                    0, -3, 0, 3, (0.0, "#3E7D3A"), (0.5, "#1F5230"), (1.0, "#12351F")
                ),
            )
            ligne(0, 0, l * 0.95, 0, "#8FB865", 0.22)
            if detail:
                for i in range(2, 9):
                    for s in (-1, 1):
                        ligne(
                            l * i / 10,
                            0,
                            l * (i + 1.2) / 10,
                            s * l * 0.11,
                            rgba("#8FB865", 140),
                            0.13,
                        )
            painter.restore()

        for cx, cy, r, rot in (
            (91, 92, 4.4, 10),
            (96.5, 85.5, 3.4, 45),
            (83, 97, 3.3, -20),
            (96, 97.5, 3.0, 30),
        ):
            lueur(cx + 0.6, cy + 1, r * 1.2, r, "#06180E", 160)
            for i in range(5):
                painter.save()
                painter.translate(cx, cy)
                painter.rotate(rot + i * 72)
                petale = forme(
                    (0, 0),
                    (-r * 0.75, -r * 0.3, -r * 0.65, -r * 1.1, r * 0.1, -r),
                    (r * 0.65, -r * 0.9, r * 0.4, -r * 0.3, 0, 0),
                )
                g = QRadialGradient(QPointF(0, 0), r)
                for pos, couleur in (
                    (0.0, "#F29A16"),
                    (0.3, "#FFD84A"),
                    (0.62, "#FFF8E4"),
                    (1.0, "#F1E7DF"),
                ):
                    g.setColorAt(pos, QColor(couleur))
                remplir(petale, g)
                trait(petale, rgba("#B9A39B", 110), 0.12)
                painter.restore()

    # 1.9 -- Drapeau local, sans mât -------------------------------------------

    def drapeau():
        l, h = 19.5, 13.0
        rouge = "#CE1126"
        painter.save()
        painter.translate(5, 5)
        cadre = QPainterPath()
        cadre.addRoundedRect(QRectF(0, 0, l, h), 0.7, 0.7)
        for d, a in ((1.0, 30), (0.6, 45), (0.3, 60)):
            ombre = QPainterPath()
            ombre.addRoundedRect(QRectF(d * 0.6, d, l, h), 1.0, 1.0)
            remplir(ombre, rgba("#000000", a))
        painter.setClipPath(cadre, Qt.ClipOperation.IntersectClip)
        painter.fillRect(QRectF(0, 0, l, h), QColor(rouge))

        # Tricolore français au canton, liseré de blanc.
        cl, ch = 8.4, 5.6
        painter.fillRect(QRectF(0, 0, cl + 0.5, ch + 0.5), QColor("#FFFFFF"))
        for i, couleur in enumerate(("#002654", "#FFFFFF", "#CE1126")):
            painter.fillRect(QRectF(i * cl / 3, 0, cl / 3, ch), QColor(couleur))

        # Quatre triangles blancs, pointes vers le centre.
        cx, cy, d = l * 0.68, h * 0.55, h * 0.27
        painter.fillRect(QRectF(cx - d, cy - d, 2 * d, 2 * d), QColor("#FFFFFF"))
        for s in (-1, 1):
            ligne(cx - d, cy - s * d, cx + d, cy + s * d, rouge, 0.75)

        plis = degrade(
            0,
            0,
            l,
            2,
            (0.0, rgba("#000000", 0)),
            (0.3, rgba("#FFFFFF", 34)),
            (0.52, rgba("#000000", 40)),
            (0.75, rgba("#FFFFFF", 30)),
            (1.0, rgba("#000000", 55)),
        )
        painter.fillRect(QRectF(0, 0, l, h), QBrush(plis))
        painter.restore()

    # 1.10 -- Composition générale ---------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        lagon()
        motu()
        rivage()
        cocotier((34, 77), (28, 51), 0.9, "#1C4A34", "#5C9550", 231)
        cocotier((93, 79), (91, 41), 1.3, "#1C4A34", "#649C52", 241)
        pelouse()
        cathedrale()
        cocotier((99, 90), (96.5, 56), 1.4, "#123825", "#4C8444", 251)
        tapa()
        tanoa()
        frangipaniers()
        drapeau()
    finally:
        painter.restore()
