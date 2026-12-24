################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.253 – Vanuatu                                                            #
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


def draw_vanuatu_icon(
    painter: QPainter,
    centre: QPointF,
    taille: float,
    avec_ciel: bool = True,
):
    """
    Dessine le Vanuatu dans une zone locale de 100 x 100.

    Crépuscule sur l'île de Tanna : le Yasur et son panache de cendres, leur
    reflet dans le lagon, une pirogue à balancier, une case sur la pointe,
    des tambours à fente inspirés de ceux d'Ambrym, des cocotiers et le
    drapeau.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 500))
    HORIZON = 60.0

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

    # 1.2 -- Ciel --------------------------------------------------------------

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
                    (0.0, "#0B1028"),
                    (0.3, "#1F2249"),
                    (0.55, "#4D3563"),
                    (0.76, "#9C4F62"),
                    (0.9, "#DB7C58"),
                    (1.0, "#F6B56C"),
                )
            ),
        )
        alea = random.Random(253)
        for _ in range(nombre(130)):
            x, y = alea.uniform(0, 100), alea.uniform(0, 34) ** 1.02
            r = alea.random() ** 3 * 0.16 + 0.04
            ovale(x, y, r, r, rgba("#FFF2DD", 200 * (1 - y / 40)))
        lueur(8, 59, 46, 15, "#FFC27A", 150)

        # Voiles de nuages très fins, faits de traits superposés.
        for cx, cy, l, couleur in (
            (20, 37, 30, "#D2707A"),
            (8, 46, 24, "#F09A6E"),
            (36, 50, 22, "#FFB779"),
            (90, 48, 20, "#E88A6C"),
        ):
            for _ in range(nombre(70)):
                x = cx + alea.gauss(0, l * 0.28)
                y = cy + alea.gauss(0, 0.8)
                w = alea.uniform(2, 9)
                trait(
                    arc(x - w, y, x, y - 0.35, x + w, y),
                    rgba(couleur, alea.randint(20, 65)),
                    alea.uniform(0.15, 0.6),
                )

    # 1.3 -- Panache de cendres ------------------------------------------------

    def panache():
        alea = random.Random(678)
        # Grosses volutes (x, y, rayon), des plus lointaines au cratère.
        volutes = (
            (103, 3, 13),
            (90, 6, 11.5),
            (79, 7, 9.5),
            (71, 11, 8.5),
            (65, 14, 6.5),
            (65, 17, 6.5),
            (63, 19, 6),
            (60.5, 20.5, 5.5),
            (59, 23, 5),
            (59.5, 25.5, 4.6),
            (60.5, 27.5, 4),
            (60, 29.5, 3.4),
            (60, 31, 2.8),
        )
        for cx, cy, rayon in volutes:
            chaleur = max(0.0, (cy - 8) / 22)
            lueur(
                cx,
                cy,
                rayon * 1.35,
                rayon * 1.15,
                melanger("#453A60", "#3A1C30", chaleur),
                235,
            )
            # Bourgeonnements : sombres en haut, rougis par le cratère en bas.
            for _ in range(nombre(48)):
                angle = alea.uniform(0, 2 * math.pi)
                d = rayon * math.sqrt(alea.random()) * 0.9
                x, y = cx + d * math.cos(angle), cy + d * math.sin(angle) * 0.8
                r = rayon * alea.uniform(0.16, 0.34)
                bas = (y - cy) / rayon
                ombre = melanger("#4A3A5E", "#241F3C", 0.5 - bas)
                lueur(x, y, r, r, ombre, 200)
                if bas > 0.05:
                    lueur(
                        x,
                        y + r * 0.35,
                        r * 0.85,
                        r * 0.6,
                        melanger("#96607A", "#FF8A42", chaleur * 1.2),
                        90 + 130 * bas,
                    )
                elif bas < -0.35:
                    lueur(x - r * 0.2, y - r * 0.35, r * 0.7, r * 0.45, "#7D6C9E", 115)

    # 1.4 -- Le Yasur ----------------------------------------------------------

    def volcan():
        lointain = crete([(-2, 55), (9, 51), (18, 56), (28, 53), (42, 59.5)], 1.4, 11)
        remplir(poly(lointain + [(42, HORIZON), (-2, HORIZON)]), "#63415F")

        gauche = crete([(13, HORIZON), (32, 52), (44, 41), (52.5, 31.5)], 1.1, 21)
        levre = crete([(52.5, 31.5), (57, 33.8), (62, 33.2), (68, 30.5)], 0.7, 22)
        droite = crete([(68, 30.5), (76, 39), (88, 50), (108, HORIZON)], 1.2, 23)
        cone = poly(gauche + levre[1:] + droite[1:])

        lueur(60, 32, 26, 19, "#FF7A2E", 170)
        remplir(
            cone,
            degrade(
                20, 0, 95, 0, (0.0, "#3A2640"), (0.45, "#271C33"), (1.0, "#16162A")
            ),
        )

        painter.save()
        painter.setClipPath(cone, Qt.ClipOperation.IntersectClip)
        # Ravines de cendre qui descendent du cratère.
        alea = random.Random(31)
        for _ in range(nombre(230)):
            x0 = alea.uniform(52, 68)
            pente = (x0 - 60) * alea.uniform(1.6, 4.2) + alea.uniform(-4, 4)
            y0 = alea.uniform(32, 46)
            y1 = y0 + alea.uniform(5, 22)
            x1 = x0 + pente * (y1 - y0) / 22
            x0 += pente * (y0 - 32) / 22
            x1 += pente * (y0 - 32) / 22
            clair = x0 < 60
            trait(
                arc(
                    x0,
                    y0,
                    (x0 + x1) / 2 + alea.uniform(-1.2, 1.2),
                    (y0 + y1) / 2,
                    x1,
                    y1,
                ),
                rgba("#8A5262" if clair else "#0C0C1C", alea.randint(45, 120)),
                alea.uniform(0.12, 0.5),
            )
        lueur(60, 33, 15, 9, "#FF6A24", 165)
        lueur(14, 60, 30, 12, "#C96A6A", 90)
        painter.restore()

        # Cratère incandescent.
        lueur(60.2, 32.6, 9, 3.2, "#FF8A2A", 255)
        lueur(60.2, 32.8, 4.6, 1.3, "#FFE3A0", 255)

        # Coulées sinueuses qui se ramifient et refroidissent.
        for graine, depart, milieu, fin in (
            (41, (57.6, 33.6), (55, 40), (50.5, 49)),
            (44, (55, 40), (55.5, 43), (54.5, 46.5)),
            (42, (62.6, 33.4), (65, 39), (70.5, 45.5)),
        ):
            pts = crete([depart, milieu, fin], 1.3, graine, 4)
            for i, (a, b) in enumerate(zip(pts, pts[1:])):
                t = i / len(pts)
                ligne(*a, *b, rgba("#FF4A16", 60 * (1 - t)), 1.1 * (1 - t) + 0.2)
                ligne(
                    *a,
                    *b,
                    rgba(melanger("#FFC766", "#B8301A", t), 240 - 120 * t),
                    0.42 * (1 - t) + 0.08
                )

        # Gerbe de lave : trajectoires balistiques qui s'éteignent.
        alea = random.Random(43)
        for _ in range(nombre(95)):
            vx, vy = alea.gauss(0, 4.6), alea.uniform(5, 16)
            x0 = 60.2 + alea.uniform(-2, 2)
            duree = alea.uniform(0.5, 1.35)
            precedent = (x0, 32.5)
            for i in range(1, 9):
                t = duree * i / 8
                point = (x0 + vx * t, 32.5 - vy * (2 * t - t * t) * 0.72)
                ligne(
                    *precedent,
                    *point,
                    rgba(melanger("#FFE9A8", "#E8461C", i / 8), 70 + 20 * i),
                    0.07 + 0.02 * i
                )
                precedent = point
            if alea.random() < 0.4:
                r = alea.uniform(0.07, 0.17)
                ovale(precedent[0], precedent[1], r, r, "#FFD27A")

        # Forêt au pied du cône, en deux plans.
        vegetation(
            crete(
                [(16, 59.5), (34, 57), (52, 58.5), (70, 56.5), (86, 57.5), (104, 54)],
                1.3,
                51,
                6,
            ),
            HORIZON,
            "#1E2436",
            52,
            1.0,
            420,
        )
        vegetation(
            crete([(34, 60), (50, 59), (66, 59.5), (84, 58), (104, 57)], 0.8, 53, 6),
            HORIZON,
            "#10202A",
            54,
            0.7,
            300,
        )

    def paysage():
        ciel()
        if avec_ciel:
            panache()
        volcan()

    # 1.5 -- Palmes et cocotiers -----------------------------------------------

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

    # 1.6 -- Pointe et case de chaume ------------------------------------------

    def pointe():
        remplir(
            forme((-2, 58), (10, 59, 26, 60.5, 35, 63), (24, 65, 8, 65.5, -2, 65)),
            "#121C28",
        )
        for pied, tete_, graine in (
            ((5, 62), (3.5, 46), 61),
            ((27, 63), (30.5, 50.5), 71),
        ):
            cocotier(pied, tete_, 0.55, "#141A2A", "#5A3A48", graine)

        # Murs de bambou, porte éclairée par le foyer.
        remplir(poly([(10, 57), (24, 57), (24, 62.5), (10, 62.5)]), "#2A1C27")
        if detail:
            for i in range(24):
                ligne(
                    10.3 + i * 0.58,
                    57.2,
                    10.3 + i * 0.58,
                    62.3,
                    rgba("#A0624C", 110),
                    0.16,
                )
        lueur(17, 61, 6, 3.4, "#FF9A3C", 150)
        remplir(poly([(15.6, 62.5), (15.6, 59), (18.4, 59), (18.4, 62.5)]), "#FFB45A")
        remplir(
            poly([(17.3, 62.5), (17.3, 59.6), (18.4, 59.3), (18.4, 62.5)]), "#8A3F24"
        )

        # Haut toit à deux pans et chaume brin par brin.
        toit = forme(
            (6.5, 58.5),
            (11, 55, 13, 50.5, 14, 48.5),
            (17, 48, 19, 48, 21, 48.8),
            (23, 52, 25, 55.5, 28, 58.5),
        )
        remplir(
            toit,
            degrade(6, 0, 28, 0, (0.0, "#7A4A40"), (0.5, "#4B2F36"), (1.0, "#2A1D2A")),
        )
        painter.save()
        painter.setClipPath(toit, Qt.ClipOperation.IntersectClip)
        alea = random.Random(62)
        for _ in range(nombre(480)):
            x, y = alea.uniform(6, 28), alea.uniform(48, 58.5)
            dx = (x - 17) * 0.09
            ligne(
                x,
                y,
                x + dx,
                y + alea.uniform(0.8, 1.9),
                rgba(
                    alea.choice(("#D29463", "#9A6248", "#1A111C")),
                    alea.randint(80, 170),
                ),
                0.13,
            )
        painter.restore()
        ligne(14, 48.5, 21, 48.8, "#1C121C", 0.8)

    # 1.7 -- Lagon et reflets --------------------------------------------------

    def lagon():
        eau = QPainterPath()
        eau.addRect(QRectF(0, HORIZON, 100, 40))
        remplir(eau, "#173C50")

        painter.save()
        painter.setClipPath(eau, Qt.ClipOperation.IntersectClip)
        painter.translate(0, HORIZON)
        painter.scale(1, -0.82)
        painter.translate(0, -HORIZON)
        painter.setOpacity(painter.opacity() * 0.85)
        paysage()
        painter.restore()

        remplir(
            eau,
            degrade(
                0,
                HORIZON,
                0,
                92,
                (0.0, rgba("#3A4B66", 45)),
                (0.45, rgba("#0F4A5C", 110)),
                (1.0, rgba("#061C2C", 225)),
            ),
        )

        # Rides en perspective, qui brisent le reflet.
        alea = random.Random(81)
        for _ in range(nombre(900)):
            prof = alea.random() ** 1.4
            y = HORIZON + 0.4 + prof * 33
            x = alea.uniform(-6, 106)
            l = 0.6 + prof * 5.5 * alea.uniform(0.4, 1.2)
            couleur = alea.choice(
                ("#06202F", "#0B3345", "#2C7C84", "#7C6484", "#E0917A")
            )
            trait(
                arc(x - l / 2, y, x, y - 0.25 * prof, x + l / 2, y),
                rgba(couleur, alea.randint(45, 150)),
                0.1 + prof * 0.4,
            )

        # Colonne de lumière sous le cratère.
        for _ in range(nombre(260)):
            prof = alea.random()
            y = HORIZON + 0.6 + prof * 28
            x = 60.5 + alea.gauss(0, 1.0 + prof * 3.2)
            l = alea.uniform(0.3, 1.0 + prof * 2.2)
            ligne(
                x - l,
                y,
                x + l,
                y,
                rgba(alea.choice(("#FF8A30", "#FFB45E", "#FFDB96")), 215 - 140 * prof),
                0.12 + prof * 0.3,
            )
        ligne(0, HORIZON + 0.15, 100, HORIZON + 0.15, rgba("#F5A879", 110), 0.22)

    # 1.8 -- Pirogue à balancier -----------------------------------------------

    def pirogue():
        nuit = "#0A0C16"
        # Reflet tremblé de la coque et du pagayeur.
        alea = random.Random(91)
        for _ in range(nombre(150)):
            y = 77.5 + alea.random() * 7
            x = 46 + alea.gauss(0, 9 - (y - 77.5) * 0.9)
            ligne(
                x - alea.uniform(0.5, 2.4),
                y,
                x + alea.uniform(0.5, 2.4),
                y,
                rgba("#041019", 175 - (y - 77.5) * 18),
                0.35,
            )

        coque = forme(
            (24, 73),
            (31, 75.8, 58, 76.6, 70, 71.4),
            (66, 77.4, 57, 79, 46, 79),
            (35, 79, 28, 77, 24, 73),
        )
        remplir(coque, degrade(0, 73, 0, 79, (0.0, "#3A2027"), (1.0, nuit)))
        trait(arc(24.3, 73.2, 47, 79.2, 69.8, 71.6), "#F09A66", 0.32)
        trait(arc(28, 76.3, 46, 79.6, 66, 75), rgba("#A85848", 150), 0.18)

        # Pagayeur penché vers l'avant, en silhouette.
        remplir(
            forme(
                (43.6, 75.8),
                (43.8, 72.8, 45.2, 69.4, 48.4, 67.2),
                (49.6, 66.6, 51.2, 67.2, 51.2, 68.6),
                (50.2, 70.4, 48.6, 72.4, 48.4, 74),
                (50, 74.2, 52.6, 73.2, 53.6, 75.8),
            ),
            nuit,
        )
        ligne(50.3, 67.6, 51, 66.4, nuit, 1.0)
        ovale(51.5, 65.2, 1.25, 1.45, nuit)
        lueur(51.1, 64.4, 1.7, 1.35, nuit, 255)
        # Pagaie tenue à deux mains, puis les bras.
        ligne(50.8, 66.8, 58.6, 80.4, "#2A1820", 0.42)
        remplir(
            forme(
                (58.1, 79.4),
                (59.8, 80.2, 61.2, 83, 60.4, 84),
                (59, 84, 57.6, 81.2, 58.1, 79.4),
            ),
            nuit,
        )
        for coude, main in (((53, 70.2), (51.5, 68)), ((51.6, 72.6), (54.4, 73.1))):
            ligne(49.3, 68.6, *coude, nuit, 1.05)
            ligne(*coude, *main, nuit, 0.75)
            ovale(*main, 0.5, 0.5, nuit)
        # Liseré du couchant sur le dos et du volcan sur le visage.
        trait(arc(44, 74.6, 45, 69.4, 48.8, 67.1), rgba("#E8895C", 190), 0.2)
        trait(arc(52.2, 64.1, 53, 65.3, 52.3, 66.3), "#FFA368", 0.2)

        # Balancier au premier plan : deux traverses, attaches et flotteur.
        for x in (36, 59):
            trait(arc(x, 75.4, x - 1, 76.4, x - 3, 81.2), nuit, 0.65)
            trait(arc(x, 75.2, x - 1.1, 76.2, x - 3, 80.6), rgba("#D9855C", 150), 0.15)
        flotteur = forme(
            (27, 80.6), (32, 83, 52, 83, 62, 80.2), (52, 82, 36, 81.8, 27, 80.6)
        )
        remplir(flotteur, nuit)
        trait(flotteur, nuit, 0.5)
        trait(arc(28, 80.6, 44, 82.2, 61, 80.3), rgba("#F09A66", 200), 0.22)

        # Sillage.
        for dx, y, l in ((-5, 77.6, 9), (-9, 79, 7), (20, 78.6, 8), (50, 75.2, 6)):
            trait(
                arc(24 + dx, y, 24 + dx + l / 2, y - 0.3, 24 + dx + l, y),
                rgba("#B9D8D2", 110),
                0.22,
            )

    def forme_ouverte(*points):
        return poly(list(points), ferme=False)

    # 1.9 -- Rivage, tambours à fente et feuillages ----------------------------

    def rivage():
        sable = forme(
            (-2, 83),
            (14, 85, 22, 92, 42, 93.5),
            (62, 95, 80, 89, 102, 87),
            (102, 92, 102, 98, 102, 102),
            (60, 102, 30, 102, -2, 102),
        )
        remplir(sable, degrade(0, 83, 0, 100, (0.0, "#4A3444"), (1.0, "#100D18")))
        ecume = QPainterPath(QPointF(-2, 83))
        ecume.cubicTo(14, 85, 22, 92, 42, 93.5)
        ecume.cubicTo(62, 95, 80, 89, 102, 87)
        alea = random.Random(95)
        for _ in range(nombre(420)):
            p = ecume.pointAtPercent(alea.random())
            y = p.y() + alea.gauss(-0.2, 0.45)
            r = alea.uniform(0.08, 0.32)
            ovale(p.x(), y, r * 2.2, r * 0.6, rgba("#E9D5D6", alea.randint(50, 160)))
        painter.save()
        painter.setClipPath(sable, Qt.ClipOperation.IntersectClip)
        for _ in range(nombre(700)):
            x, y = alea.uniform(0, 100), alea.uniform(84, 100)
            ovale(
                x,
                y,
                0.14,
                0.09,
                rgba(alea.choice(("#C98A78", "#06050C")), alea.randint(60, 150)),
            )
        painter.restore()

    def tambour(x, haut, base, d, graine):
        """Tronc évidé et sculpté, patiné par le temps."""
        lueur(x - d * 0.4, base, d * 2.6, 1.6, "#000000", 190)
        tronc = forme(
            (x - d, base),
            (x - d * 0.9, base - 12, x - d * 1.05, haut + 14, x - d * 0.95, haut + 6),
            (x - d * 0.9, haut + 1, x - d * 0.35, haut, x, haut - 4),
            (x + d * 0.35, haut, x + d * 0.9, haut + 1, x + d * 0.95, haut + 6),
            (x + d * 1.05, haut + 14, x + d * 0.9, base - 12, x + d, base),
        )
        remplir(
            tronc,
            degrade(
                x - d,
                0,
                x + d,
                0,
                (0.0, "#100B12"),
                (0.55, "#37222A"),
                (0.88, "#7A4434"),
                (1.0, "#D47A4A"),
            ),
        )
        painter.save()
        painter.setClipPath(tronc, Qt.ClipOperation.IntersectClip)
        alea = random.Random(graine)
        for _ in range(nombre(130)):
            xx, yy = x + alea.uniform(-d, d), alea.uniform(haut - 3, base)
            trait(
                arc(
                    xx,
                    yy,
                    xx + alea.uniform(-0.4, 0.4),
                    yy + 2,
                    xx,
                    yy + alea.uniform(2, 6),
                ),
                rgba(alea.choice(("#08050A", "#B0704E")), alea.randint(50, 130)),
                0.12,
            )
        painter.restore()

        # Visage en relief : arcades, yeux concentriques et long nez.
        def grave(path, epaisseur=0.34):
            painter.save()
            painter.translate(-0.22, -0.22)
            trait(path, "#0B070C", epaisseur * 1.5)
            painter.restore()
            trait(path, rgba("#B8734E", 215), epaisseur)

        for s in (-1, 1):
            cx, cy = x + s * d * 0.45, haut + 8
            for k in (1.0, 0.62):
                oeil = QPainterPath()
                oeil.addEllipse(QPointF(cx, cy), d * 0.36 * k, d * 0.46 * k)
                grave(oeil, 0.26)
            ovale(cx, cy, d * 0.08, d * 0.1, "#0B070C")
            grave(arc(x, haut + 4.6, cx, haut + 2, x + s * d * 0.88, haut + 7), 0.45)
        grave(
            forme_ouverte(
                (x, haut + 5),
                (x - d * 0.14, haut + 12.6),
                (x + d * 0.14, haut + 12.6),
                (x, haut + 5),
            ),
            0.28,
        )

        fente = forme(
            (x, haut + 15),
            (x + d * 0.34, haut + 18, x + d * 0.34, base - 9, x, base - 6),
            (x - d * 0.34, base - 9, x - d * 0.34, haut + 18, x, haut + 15),
        )
        remplir(fente, "#040206")
        grave(fente, 0.3)
        for y in (haut + 1.8, haut + 13.8, base - 4.4):
            zigzag = [(x - d + i * d / 4, y - (i % 2) * 1.1) for i in range(9)]
            grave(forme_ouverte(*zigzag), 0.24)

    def feuillages():
        nuit = "#05070D"
        for x, y, fx, fy, g in (
            (-3, 101, 14, 91, 101),
            (-3, 101, 3, 85, 102),
            (-2, 102, 22, 99, 103),
            (103, 101, 77, 93, 104),
            (103, 100, 84, 84, 105),
            (102, 102, 68, 101, 106),
        ):
            palme(x, y, fx, fy, nuit, "#24303A", g)

    # 1.10 -- Drapeau du Vanuatu, sans mât -------------------------------------

    def drapeau():
        h = 13.0
        l = h * 36 / 19
        jaune, noir = "#FDCE12", "#000000"
        painter.save()
        painter.translate(5, 5)
        cadre = QPainterPath()
        cadre.addRoundedRect(QRectF(0, 0, l, h), 0.7, 0.7)
        for d, a in ((1.0, 30), (0.6, 45), (0.3, 60)):
            ombre = QPainterPath()
            ombre.addRoundedRect(QRectF(d * 0.6, d, l, h), 1.0, 1.0)
            remplir(ombre, rgba("#000000", a))

        painter.setClipPath(cadre, Qt.ClipOperation.IntersectClip)
        painter.fillRect(QRectF(0, 0, l, h / 2), QColor("#D21034"))
        painter.fillRect(QRectF(0, h / 2, l, h / 2), QColor("#009543"))
        fourche = l * 0.42
        remplir(poly([(0, 0), (fourche, h / 2), (0, h)]), noir)
        y_couche = forme_ouverte((0, 0), (fourche, h / 2), (0, h))
        y_couche.moveTo(fourche, h / 2)
        y_couche.lineTo(l + 2, h / 2)
        for couleur, epaisseur in ((noir, h * 0.23), (jaune, h * 0.11)):
            painter.strokePath(y_couche, QPen(QColor(couleur), epaisseur))

        # Défense de sanglier, effilée, et deux feuilles de namele croisées.
        cx, cy, r = l * 0.135, h / 2, h * 0.2
        exterieur, interieur = [], []
        for i in range(41):
            t = i / 40
            a = math.radians(-65 + 310 * t)
            demi = h * 0.048 * math.sin(math.pi * (0.08 + 0.84 * t))
            exterieur.append(
                (cx + (r + demi) * math.cos(a), cy + (r + demi) * math.sin(a))
            )
            interieur.append(
                (cx + (r - demi) * math.cos(a), cy + (r - demi) * math.sin(a))
            )
        remplir(poly(exterieur + interieur[::-1]), jaune)
        for s in (-1, 1):
            x1, y1 = cx - s * r * 0.5, cy + r * 0.55
            x2, y2 = cx + s * r * 0.45, cy - r * 0.6
            ligne(x1, y1, x2, y2, jaune, 0.2)
            for i in range(1, 7):
                t = i / 7
                px, py = x1 + (x2 - x1) * t, y1 + (y2 - y1) * t
                ligne(px, py, px, py - 0.65, jaune, 0.13)
                ligne(px, py, px + s * 0.65, py, jaune, 0.13)

        # Plis discrets du tissu.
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

    # 1.11 -- Composition générale ---------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        paysage()
        lagon()
        pointe()
        pirogue()
        rivage()
        tambour(9.5, 66, 95, 4.3, 111)
        tambour(18.5, 74, 97, 3.3, 112)
        cocotier((93, 101), (87.5, 37), 2.1, "#090C17", "#4C3550", 121)
        cocotier((99, 101), (98, 58), 1.3, "#070912", "#33283F", 141)
        feuillages()

        # Léger assombrissement des bords.
        bords = QRadialGradient(QPointF(52, 46), 75)
        bords.setColorAt(0.55, rgba("#000000", 0))
        bords.setColorAt(1.0, rgba("#03040C", 120))
        painter.fillRect(QRectF(0, 0, 100, 100), QBrush(bords))
        drapeau()
    finally:
        painter.restore()
