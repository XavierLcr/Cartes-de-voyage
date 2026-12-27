################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.235 – Timor-Leste                                                        #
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


def draw_timor_leste_icon(
    painter: QPainter,
    centre: QPointF,
    taille: float,
    avec_ciel: bool = True,
    avec_drapeau: bool = True,
):
    """
    Aube sur la côte de Díli : les reliefs de Timor, Cristo Rei, une maison
    traditionnelle, une pirogue à balancier, un textile tais et la flore tropicale.

    La scène est dessinée dans une grille de 100 x 100. Les formes principales
    restent lisibles aux petites tailles ; les textures se densifient avec la
    taille demandée. Toutes les graines sont locales pour un rendu stable.
    """

    detail = taille >= 96
    fin = taille >= 220
    densite = max(0.25, min(1.0, taille / 420))
    HORIZON = 55.0

    # Palette : azur du matin, ocre du chaume, vert de la forêt et rouge du drapeau.
    rouge = "#C9252D"
    rouge_sombre = "#8E1F2D"
    or_ = "#F2C14E"
    noir = "#171923"
    blanc = "#FFF8E8"
    bois = "#6B432E"
    bois_clair = "#B87945"
    vert = "#285B43"
    vert_clair = "#5D8B4D"
    vert_sombre = "#173C35"

    # 1.1 -- Outils de dessin --------------------------------------------------

    def nombre(n):
        """Nombre d'éléments de texture, adapté à la taille de l'icône."""
        return max(3, int(n * densite))

    def rgba(couleur, alpha=255):
        q = QColor(couleur) if isinstance(couleur, str) else QColor(couleur)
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

    def forme(depart, *segments, ferme=True):
        """Contour avec lignes (2), courbes quadratiques (4) ou cubiques (6)."""
        path = QPainterPath(QPointF(*depart))
        for segment in segments:
            if len(segment) == 2:
                path.lineTo(*segment)
            elif len(segment) == 4:
                path.quadTo(*segment)
            else:
                path.cubicTo(*segment)
        if ferme:
            path.closeSubpath()
        return path

    def poly(points, ferme=True):
        return forme(points[0], *points[1:], ferme=ferme)

    def rect(x, y, l, h):
        return poly([(x, y), (x + l, y), (x + l, y + h), (x, y + h)])

    def arc(x1, y1, cx, cy, x2, y2):
        path = QPainterPath(QPointF(x1, y1))
        path.quadTo(QPointF(cx, cy), QPointF(x2, y2))
        return path

    def degrade(x1, y1, x2, y2, *arrets):
        g = QLinearGradient(x1, y1, x2, y2)
        for position, couleur in arrets:
            g.setColorAt(position, QColor(couleur) if isinstance(couleur, str) else couleur)
        return g

    def remplir(path, couleur):
        if isinstance(couleur, str):
            couleur = QColor(couleur)
        painter.fillPath(path, QBrush(couleur))

    def tracer(path, couleur, epaisseur):
        pen = QPen(QColor(couleur) if isinstance(couleur, str) else couleur, epaisseur)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        painter.strokePath(path, pen)

    def ligne(x1, y1, x2, y2, couleur, epaisseur):
        tracer(forme((x1, y1), (x2, y2), ferme=False), couleur, epaisseur)

    def ovale(x, y, rx, ry, couleur):
        path = QPainterPath()
        path.addEllipse(QPointF(x, y), rx, ry)
        remplir(path, couleur)

    def disque(x, y, r, couleur):
        ovale(x, y, r, r, couleur)

    def lueur(x, y, rx, ry, couleur, alpha=200):
        """Halo elliptique aux bords fondus."""
        painter.save()
        painter.translate(x, y)
        painter.scale(rx, ry)
        g = QRadialGradient(QPointF(0, 0), 1)
        g.setColorAt(0, rgba(couleur, alpha))
        g.setColorAt(0.55, rgba(couleur, alpha * 0.62))
        g.setColorAt(1, rgba(couleur, 0))
        ovale(0, 0, 1, 1, g)
        painter.restore()

    def nuage(cx, base, largeur, hauteur, graine):
        """Nuage effilé, éclairé par le soleil levant."""
        alea = random.Random(graine)
        contour = forme(
            (cx - largeur * 0.50, base),
            (
                cx - largeur * 0.43,
                base - hauteur * 0.18,
                cx - largeur * 0.30,
                base - hauteur * 0.25,
                cx - largeur * 0.22,
                base - hauteur * 0.52,
            ),
            (
                cx - largeur * 0.12,
                base - hauteur * 0.92,
                cx + largeur * 0.04,
                base - hauteur * 0.98,
                cx + largeur * 0.13,
                base - hauteur * 0.52,
            ),
            (
                cx + largeur * 0.25,
                base - hauteur * 0.78,
                cx + largeur * 0.39,
                base - hauteur * 0.35,
                cx + largeur * 0.50,
                base,
            ),
            (
                cx + largeur * 0.20,
                base + hauteur * 0.10,
                cx - largeur * 0.20,
                base + hauteur * 0.10,
                cx - largeur * 0.50,
                base,
            ),
        )
        remplir(
            contour,
            degrade(
                0,
                base - hauteur,
                0,
                base + hauteur * 0.1,
                (0.0, "#FFF4DE"),
                (0.52, "#E9C7BC"),
                (1.0, "#A58CA5"),
            ),
        )
        painter.save()
        painter.setClipPath(contour, Qt.ClipOperation.IntersectClip)
        for dx, dy, rx, ry in (
            (-0.22, -0.28, 0.18, 0.20),
            (0.02, -0.48, 0.20, 0.25),
            (0.25, -0.20, 0.14, 0.16),
        ):
            ovale(
                cx + dx * largeur,
                base + dy * hauteur,
                rx * largeur,
                ry * hauteur,
                rgba("#FFFFFF", 52 if detail else 35),
            )
        painter.restore()
        ligne(
            cx - largeur * 0.42,
            base + 0.35,
            cx + largeur * 0.42,
            base + 0.35,
            rgba("#8D7898", 80),
            0.25,
        )

    def oiseau(x, y, e, couleur="#344C5B"):
        tracer(arc(x - 3 * e, y, x - 1.4 * e, y - 1.8 * e, x, y), couleur, 0.40 * e)
        tracer(arc(x, y, x + 1.4 * e, y - 1.8 * e, x + 3 * e, y), couleur, 0.40 * e)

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

    def feuille(x, y, angle, l, couleur, nervure=True):
        painter.save()
        painter.translate(x, y)
        painter.rotate(angle)
        forme_feuille = forme(
            (0, 0),
            (l * 0.25, -l * 0.34, l * 0.72, -l * 0.30, l, 0),
            (l * 0.72, l * 0.28, l * 0.25, l * 0.32, 0, 0),
        )
        remplir(forme_feuille, couleur)
        if nervure:
            ligne(0, 0, l * 0.94, 0, rgba("#B5C77A", 150), 0.24)
            if detail:
                for k in (0.25, 0.43, 0.61, 0.77):
                    for s in (-1, 1):
                        ligne(
                            l * k,
                            0,
                            l * (k + 0.12),
                            s * l * 0.15 * (1 - k * 0.5),
                            rgba("#B5C77A", 85),
                            0.18,
                        )
        painter.restore()

    def palmier(pied, controle, tete, envergure, sombre=False):
        """Cocotier annelé, palmes à folioles et noix de coco."""
        axe = QPainterPath(QPointF(*pied))
        axe.quadTo(QPointF(*controle), QPointF(*tete))
        tracer(axe, "#242923" if sombre else bois, envergure * 0.14)
        tracer(axe, "#6E4C35" if sombre else bois_clair, envergure * 0.070)
        for i in range(1, 14 if detail else 7):
            p = axe.pointAtPercent(i / (14 if detail else 7))
            ligne(
                p.x() - envergure * 0.065,
                p.y() + 0.18,
                p.x() + envergure * 0.065,
                p.y() - 0.18,
                "#332A24",
                0.23,
            )

        x, y = tete
        alea = random.Random(int((x + 100) * 1000 + (y + 100) * 10 + envergure))
        directions = (
            (-1.05, 0.28),
            (-0.95, -0.28),
            (-0.50, -0.68),
            (0.10, -0.80),
            (0.68, -0.58),
            (1.05, -0.08),
            (0.82, 0.48),
        )
        for i, (dx, dy) in enumerate(directions):
            fx, fy = x + dx * envergure, y + dy * envergure
            palme = arc(
                x,
                y,
                x + dx * envergure * 0.48,
                y + dy * envergure * 0.48 - envergure * 0.26,
                fx,
                fy,
            )
            couleur = (
                ("#102F31", "#1C4540", "#315D48")[i % 3]
                if sombre
                else ("#174C3D", "#2E7650", "#62A85B")[i % 3]
            )
            n = 12 if detail else 6
            for k in range(1, n):
                t = k / n
                p = palme.pointAtPercent(t)
                q = palme.pointAtPercent(min(1.0, t + 0.02))
                angle = math.atan2(q.y() - p.y(), q.x() - p.x())
                long = envergure * 0.25 * math.sin(math.pi * (0.12 + 0.84 * t))
                long *= alea.uniform(0.82, 1.15)
                for s in (-1, 1):
                    a = angle + s * 0.95 + alea.uniform(-0.10, 0.10)
                    bx = p.x() + math.cos(a) * long
                    by = p.y() + math.sin(a) * long * 0.55 + long * 0.32
                    if detail:
                        # Foliole effilée : un peu de volume, sans alourdir la silhouette.
                        mx = p.x() + math.cos(a) * long * 0.48
                        my = p.y() + (math.sin(a) * 0.55 + 0.32) * long * 0.48
                        nx, ny = -math.sin(a), math.cos(a)
                        w = long * 0.105
                        foliole = forme(
                            (p.x(), p.y()),
                            (mx + nx * w, my + ny * w, bx, by),
                            (mx - nx * w, my - ny * w, p.x(), p.y()),
                        )
                        remplir(foliole, couleur)
                    else:
                        ligne(p.x(), p.y(), bx, by, couleur, 0.62)
            tracer(palme, "#8FAE55" if not sombre else "#49715A", 0.32)
        for dx, dy, c in ((-1.1, 1.0, "#9A7A35"), (0.9, 0.9, "#7D8A3A"), (-0.1, 1.7, "#86642F")):
            disque(x + dx * envergure / 18, y + dy * envergure / 18, envergure * 0.055, c)

    def losange(x, y, r, couleur):
        remplir(poly([(x, y - r), (x + r * 0.72, y), (x, y + r), (x - r * 0.72, y)]), couleur)

    # 1.2 -- Ciel d'aube -------------------------------------------------------

    def ciel():
        if not avec_ciel:
            painter.fillRect(QRectF(0, 0, 100, HORIZON + 2), QColor("#8CB7C1"))
            return
        painter.fillRect(
            QRectF(0, 0, 100, HORIZON + 2),
            QBrush(
                degrade(
                    0,
                    0,
                    0,
                    HORIZON,
                    (0.0, "#18294F"),
                    (0.24, "#355675"),
                    (0.48, "#7B6684"),
                    (0.70, "#D47778"),
                    (0.86, "#F5A56F"),
                    (1.0, "#FFD58A"),
                )
            ),
        )
        alea = random.Random(235)
        for _ in range(nombre(42)):
            y = alea.uniform(0, 25)
            disque(
                alea.uniform(0, 100),
                y,
                alea.uniform(0.10, 0.32),
                rgba("#FFF4DC", alea.randint(70, 180) * (1 - y / 38)),
            )
        lueur(60, 24, 31, 27, "#FFE2A0", 195)
        for i in range(20 if detail else 10):
            a = i * math.pi / 10 + 0.08
            r1, r2 = (7.2, 12.0) if i % 2 else (6.7, 9.2)
            ligne(
                60 + math.cos(a) * r1,
                24 + math.sin(a) * r1,
                60 + math.cos(a) * r2,
                24 + math.sin(a) * r2,
                rgba("#FFF1C0", 100),
                0.30,
            )
        disque(
            60,
            24,
            6.1,
            degrade(0, 18, 0, 30, (0.0, "#FFFBE0"), (1.0, "#FFD06A")),
        )
        nuage(18, 25, 31, 5.0, 11)
        nuage(49, 16, 23, 3.8, 12)
        nuage(91, 37, 29, 5.2, 13)
        nuage(5, 43, 25, 3.0, 14)
        for x, y, e in ((17, 12, 0.65), (24, 16, 0.45), (61, 11, 0.55), (67, 15, 0.35)):
            oiseau(x, y, e)

    # 1.3 -- Montagnes de Timor ------------------------------------------------

    def montagnes():
        lointain = crete(
            [(-5, 55), (8, 48), (17, 51), (29, 43), (37, 47), (48, 37), (58, 48), (70, 44), (83, 51), (105, 47)],
            1.2,
            235,
            5,
        )
        relief_lointain = poly(lointain + [(105, HORIZON + 2), (-5, HORIZON + 2)])
        remplir(relief_lointain, rgba("#77788D", 220))

        crete_principale = crete(
            [(-5, 58), (8, 52), (18, 54), (28, 43), (35, 46), (42, 30), (49, 41), (56, 37), (67, 50), (78, 45), (91, 53), (105, 50)],
            1.0,
            236,
            6,
        )
        relief = poly(crete_principale + [(105, HORIZON + 3), (-5, HORIZON + 3)])
        remplir(
            relief,
            degrade(
                0,
                30,
                0,
                59,
                (0.0, "#60777A"),
                (0.48, "#3E6465"),
                (1.0, "#274B49"),
            ),
        )
        painter.save()
        painter.setClipPath(relief, Qt.ClipOperation.IntersectClip)
        alea = random.Random(237)
        for _ in range(nombre(150)):
            x0 = alea.uniform(25, 62)
            y0 = alea.uniform(34, 48)
            x1 = x0 + alea.uniform(-8, 8)
            y1 = y0 + alea.uniform(5, 18)
            tracer(
                arc(x0, y0, (x0 + x1) / 2 + alea.uniform(-1.5, 1.5), (y0 + y1) / 2, x1, y1),
                rgba(alea.choice(("#1E4142", "#89A095", "#355B58")), alea.randint(45, 120)),
                alea.uniform(0.16, 0.48),
            )
        painter.restore()

        avant = crete(
            [(-5, 59), (10, 54), (20, 57), (31, 49), (42, 55), (53, 51), (63, 57), (75, 53), (88, 58), (105, 54)],
            0.8,
            238,
            5,
        )
        vegetation(avant, HORIZON + 4, vert_sombre, 239, 0.85, 300)
        painter.fillRect(
            QRectF(0, 51, 100, 7),
            degrade(
                0,
                51,
                0,
                58,
                (0.0, rgba("#D5C4C0", 0)),
                (1.0, rgba("#D5C4C0", 75)),
            ),
        )

    # 1.4 -- Mer, récif et reflets ---------------------------------------------

    def corail(x, y, e, couleur):
        for dx, dy in ((-1.8, -2.8), (-0.5, -4.0), (1.1, -3.2), (2.0, -1.8)):
            ligne(x, y, x + dx * e, y + dy * e, couleur, 0.60 * e)
            ligne(
                x + dx * e * 0.55,
                y + dy * e * 0.55,
                x + (dx + (0.8 if dx < 0 else -0.8)) * e,
                y + (dy - 1.0) * e,
                couleur,
                0.38 * e,
            )
        ovale(x, y, 1.1 * e, 0.55 * e, rgba(couleur, 180))

    def poisson(x, y, e, sens=1, couleur="#F4C66A"):
        ovale(x, y, 2.0 * e, 0.85 * e, rgba(couleur, 190))
        remplir(
            poly(
                [
                    (x - sens * 1.6 * e, y),
                    (x - sens * 3.0 * e, y - 1.1 * e),
                    (x - sens * 3.0 * e, y + 1.1 * e),
                ]
            ),
            rgba(couleur, 190),
        )
        disque(x + sens * 1.1 * e, y - 0.18 * e, 0.22 * e, "#173E50")

    def mer():
        painter.fillRect(
            QRectF(0, HORIZON, 100, 30),
            QBrush(
                degrade(
                    0,
                    HORIZON,
                    0,
                    85,
                    (0.0, "#55B6B1"),
                    (0.20, "#218F9D"),
                    (0.58, "#087B91"),
                    (1.0, "#075E78"),
                )
            ),
        )
        ligne(0, HORIZON, 100, HORIZON, rgba("#FFE7B0", 180), 0.50)

        # Une petite île lointaine et le récif qui annonce la côte.
        remplis = forme(
            (-5, 56),
            (4, 53, 10, 53, 16, 55),
            (23, 54, 29, 55, 35, 56),
            (-5, 56),
        )
        remplir(remplis, rgba("#397B78", 190))
        for x, y, e in ((5, 54, 0.35), (13, 54, 0.30), (25, 55, 0.28)):
            ligne(x, y + 2, x + 0.2, y - 2.5 * e, "#285E55", 0.30)
            for dx, dy in ((-1.5, -0.3), (1.4, -0.5), (-0.8, -1.4), (1.0, -1.5)):
                tracer(arc(x + 0.2, y - 2.5 * e, x + dx * e, y - 3.5 * e, x + dx * 1.8 * e, y - 2.5 * e + dy), "#285E55", 0.28)

        alea = random.Random(2350)
        for _ in range(nombre(55)):
            y = alea.uniform(56, 79)
            largeur = 1.0 + (y - 55) * 0.18
            x = 60 - (y - 55) * 0.28 + alea.uniform(-largeur, largeur)
            ligne(
                x - largeur,
                y,
                x + largeur,
                y,
                rgba("#FFE8A6", alea.randint(45, 145)),
                alea.uniform(0.18, 0.48),
            )
        for _ in range(nombre(150)):
            y = alea.uniform(57, 82)
            x = alea.uniform(-4, 100)
            l = alea.uniform(1.5, 7.0) * (0.65 + (y - 55) / 45)
            tracer(
                arc(x, y, x + l / 2, y - 0.7, x + l, y),
                rgba("#D9FFF1", alea.randint(35, 115)),
                alea.uniform(0.16, 0.36),
            )
        for x, y, e, c in (
            (8, 72, 0.75, "#8ACB9B"),
            (18, 67, 0.60, "#A4D6A0"),
            (43, 75, 0.70, "#75C7A0"),
            (88, 70, 0.72, "#73C4A0"),
        ):
            corail(x, y, e, rgba(c, 145))
        for x, y, e, sens, c in (
            (14, 63, 0.42, 1, "#F4C66A"),
            (25, 69, 0.34, -1, "#F29C68"),
            (84, 61, 0.38, 1, "#F7D77E"),
            (91, 75, 0.34, -1, "#F29C68"),
        ):
            poisson(x, y, e, sens, c)

    # 1.5 -- Cristo Rei et sa colline ------------------------------------------

    def cristo_rei():
        # La colline domine la baie sans masquer les reliefs lointains.
        colline = forme(
            (51, 67),
            (58, 64, 64, 59, 70, 57),
            (77, 54, 84, 55, 91, 58),
            (97, 60, 101, 59, 105, 60),
            (105, 73),
            (94, 70, 83, 67, 72, 67),
            (62, 67, 56, 67, 51, 67),
        )
        remplir(
            colline,
            degrade(
                0,
                55,
                0,
                82,
                (0.0, "#49715A"),
                (0.48, "#285443"),
                (1.0, "#173C35"),
            ),
        )
        vegetation(
            crete([(53, 66), (63, 61), (73, 58), (84, 58), (96, 61), (105, 60)], 0.65, 240, 4),
            67,
            "#204A3B",
            241,
            0.75,
            170,
        )
        # Deux petits arbres donnent une échelle humaine à la colline.
        for x, y, r in ((57, 61, 2.2), (91, 60, 2.5), (97, 62, 1.8)):
            ligne(x, y + 4, x, y, "#173C35", 0.55)
            disque(x, y - 1, r, "#1D4939")
            disque(x - r * 0.35, y - 1.5, r * 0.65, "#356047")
        lueur(73, 42, 22, 24, "#FFE0A0", 35)

        # Socle de pierre et globe bleu : le Cristo Rei de Díli repose bien
        # sur un globe, et pas directement sur un piédestal rectangulaire.
        ovale(73, 66, 12, 2.0, rgba("#102E2C", 150))
        for x, y, l, h, c in (
            (63, 64, 20, 2.0, "#8E968D"),
            (65, 62, 16, 2.0, "#B9B9A8"),
            (67, 60, 12, 2.0, "#D4CBB4"),
        ):
            remplir(poly([(x, y), (x + l, y), (x + l + 1, y + h), (x - 1, y + h)]), c)
            ligne(x - 0.5, y + h, x + l + 0.5, y + h, rgba("#6E7770", 150), 0.30)
        remplir(rect(69, 58, 8, 3), "#A9A99A")
        globe = QPainterPath()
        globe.addEllipse(QPointF(73, 55.5), 5.2, 5.2)
        remplir(
            globe,
            degrade(
                67,
                0,
                79,
                0,
                (0.0, "#173E65"),
                (0.42, "#276F96"),
                (0.75, "#65A9B5"),
                (1.0, "#1B4C70"),
            ),
        )
        tracer(globe, rgba("#183E5A", 210), 0.45)
        painter.save()
        painter.setClipPath(globe, Qt.ClipOperation.IntersectClip)
        tracer(arc(68, 55.5, 73, 52.5, 78, 55.5), rgba("#B9E1E0", 170), 0.35)
        tracer(arc(68, 55.5, 73, 58.5, 78, 55.5), rgba("#B9E1E0", 150), 0.35)
        ligne(73, 50.3, 73, 60.7, rgba("#B9E1E0", 150), 0.30)
        tracer(arc(73, 55.5, 68, 55.5, 73, 60.7), rgba("#B9E1E0", 130), 0.28)
        remplir(
            forme(
                (70, 52),
                (72, 51, 73, 53, 72, 55),
                (70, 56, 69, 54, 70, 52),
            ),
            rgba("#8CB89A", 150),
        )
        remplir(
            forme(
                (75, 56),
                (77, 54, 78, 56, 76, 59),
                (74, 59, 74, 57, 75, 56),
            ),
            rgba("#8CB89A", 130),
        )
        painter.restore()

        # Cristo Rei en cuivre, vu de trois quarts arrière : la robe et les
        # bras sont plus importants que le détail du visage à cette échelle.
        cuivre_sombre = "#4A2D2A"
        cuivre = "#7B4A3A"
        cuivre_clair = "#C17B52"
        cuivre_lumiere = "#E0A06B"
        painter.save()
        painter.translate(0, -2)

        # Bras ouverts, légèrement remontés aux mains, comme sur le monument.
        for points in (
            ((71, 40), (65, 40), (61, 39), (59, 36), (58, 34)),
            ((75, 40), (81, 40), (85, 39), (87, 36), (88, 34)),
        ):
            tracer(poly(points, ferme=False), cuivre_sombre, 3.2)
            tracer(poly(points, ferme=False), cuivre_clair, 2.15)
            tracer(poly(points, ferme=False), cuivre_lumiere, 0.52)
        ovale(58, 33.5, 1.05, 1.45, cuivre_clair)
        ovale(88, 33.5, 1.05, 1.45, cuivre_clair)
        for x, sens in ((57.3, -1), (88.7, 1)):
            for dy in (-0.5, 0.0, 0.5):
                ligne(x, 33.5 + dy, x + sens * 0.65, 33.1 + dy * 0.7, cuivre_sombre, 0.18)

        # Robe ample, avec un ourlet large qui vient se poser sur le globe.
        corps = forme(
            (70.5, 39.5),
            (68.5, 41, 68.5, 44, 69.5, 47),
            (67.5, 49, 65.5, 51, 65, 53),
            (67, 55, 79, 55, 81, 53),
            (80.5, 51, 78.5, 49, 76.5, 47),
            (77.5, 44, 77.5, 41, 75.5, 39.5),
            (74, 38.8, 72, 38.8, 70.5, 39.5),
        )
        remplir(
            corps,
            degrade(
                67,
                0,
                79,
                0,
                (0.0, cuivre_sombre),
                (0.30, cuivre),
                (0.68, cuivre_clair),
                (1.0, cuivre_sombre),
            ),
        )
        tracer(corps, cuivre_sombre, 0.48)
        # Plis de dos : ombres profondes et arêtes cuivrées éclairées.
        pli = forme(
            (69.5, 42),
            (73, 43, 76, 44, 77, 45),
            (75, 46, 72, 45, 70, 44),
            (69, 43, 69, 42, 69.5, 42),
        )
        remplir(pli, rgba(cuivre_lumiere, 115))
        tracer(arc(65, 53, 73, 56, 81, 53), cuivre_sombre, 0.52)

        # Cou et dos de la tête : pas d'œil, pour éviter l'effet pictogramme.
        ovale(73, 38, 1.15, 1.55, cuivre)
        painter.save()
        painter.translate(73, 34)
        painter.rotate(-5)
        painter.translate(-73, -34)
        tete = forme(
            (73, 31.5),
            (75.2, 31.5, 76, 33.2, 75.5, 35),
            (75.2, 36.5, 74.2, 37.2, 73, 37.2),
            (71.5, 37.2, 70.5, 36, 70.7, 34.2),
            (70.8, 32.5, 71.5, 31.5, 73, 31.5),
        )
        remplir(
            tete,
            degrade(
                70,
                0,
                76,
                0,
                (0.0, cuivre_sombre),
                (0.48, cuivre),
                (1.0, cuivre_clair),
            ),
        )
        tracer(tete, cuivre_sombre, 0.38)
        cheveux = forme(
            (70.5, 35.5),
            (70.2, 32, 71.5, 30.5, 73.2, 30.7),
            (75.3, 30.5, 76.3, 32.2, 75.8, 35.3),
            (74.8, 37.0, 72.0, 37.4, 70.5, 35.5),
        )
        remplir(cheveux, cuivre_sombre)
        for x, y in ((71.5, 32), (73, 31.5), (74.5, 32)):
            tracer(arc(x - 0.4, y + 1.8, x, y - 0.5, x + 0.4, y + 2.2), cuivre_clair, 0.25)
        tracer(arc(75.1, 33.2, 76.1, 34.0, 75.3, 35.0), cuivre_lumiere, 0.28)
        painter.restore()

        # Plis verticaux profonds, avec une lumière rasante sur le côté droit.
        for debut, controle, fin in (
            ((70, 42), (68, 47), (66, 52)),
            ((72, 43), (71, 48), (70, 53)),
            ((74, 43), (75, 48), (77, 53)),
            ((76, 42), (78, 47), (80, 52)),
        ):
            tracer(forme(debut, (*controle, *fin)), cuivre_sombre, 0.52)
            ligne(fin[0] + 0.35, fin[1] - 1, fin[0] + 0.45, fin[1] - 3, cuivre_lumiere, 0.20)
        ligne(77.5, 40, 80, 51, cuivre_lumiere, 0.48)
        ligne(68.5, 40, 65.5, 51, cuivre_sombre, 0.36)
        painter.restore()
        # Petite plaque et sentier sur la colline.
        remplir(rect(71, 58.5, 4, 1.4), "#8E9588")
        tracer(arc(66, 66, 72, 62, 80, 64), rgba("#D7C9A5", 150), 0.55)

    # 1.6 -- Maison traditionnelle à chaume ------------------------------------

    def maison():
        ovale(25, 79, 23, 3.0, rgba("#173C35", 120))
        # Mur en bambou, avec un léger retour latéral.
        mur = poly([(12, 62), (36, 62), (38, 79), (10, 79)])
        remplir(
            mur,
            degrade(
                10,
                0,
                38,
                0,
                (0.0, "#3B2B29"),
                (0.45, "#76503A"),
                (1.0, "#4A302B"),
            ),
        )
        remplir(poly([(36, 62), (42, 65), (42, 78), (38, 79)]), "#352728")
        for x in range(13, 37, 2):
            ligne(x, 63, x - 0.5, 78, rgba("#C28A50", 125), 0.25)
        for y in (66, 71, 76):
            ligne(11, y, 38, y, rgba("#2B2025", 170), 0.30)

        # Porte ouverte sur une lueur chaude et deux petites fenêtres.
        remplir(rect(21, 67, 8, 12), "#2A2023")
        remplir(rect(22, 68, 6, 11), degrade(0, 68, 0, 79, (0.0, "#F2B75E"), (1.0, "#8E4934")))
        ligne(25, 68, 25, 79, "#4A2A27", 0.45)
        for x in (15, 32):
            remplir(rect(x, 67, 3, 4), "#251F25")
            remplir(rect(x + 0.5, 67.5, 2, 3), "#D98B4E")
            ligne(x + 1.5, 67.5, x + 1.5, 70.5, "#6B3B2E", 0.25)

        # Toit de chaume large et légèrement galbé.
        toit = forme(
            (4, 64),
            (10, 56, 16, 47, 23, 43),
            (30, 44, 37, 54, 44, 64),
            (36, 67, 12, 68, 4, 64),
        )
        remplir(
            toit,
            degrade(
                0,
                43,
                0,
                68,
                (0.0, "#F0CD82"),
                (0.38, "#D7A65D"),
                (0.75, "#A87542"),
                (1.0, "#69432F"),
            ),
        )
        painter.save()
        painter.setClipPath(toit, Qt.ClipOperation.IntersectClip)
        alea = random.Random(2351)
        for _ in range(nombre(150 if detail else 65)):
            x_bas = alea.uniform(4, 44)
            y_bas = alea.uniform(62, 68)
            x_haut = 23 + (x_bas - 23) * 0.24 + alea.uniform(-2.0, 2.0)
            y_haut = alea.uniform(45, 54)
            ligne(
                x_haut,
                y_haut,
                x_bas,
                y_bas,
                rgba(alea.choice(("#6B432E", "#F4D58B", "#B77B43")), alea.randint(65, 155)),
                alea.uniform(0.14, 0.32),
            )
        for y in (51, 55, 59, 63):
            tracer(arc(5, y + 1.2, 23, y - 2.0, 43, y + 1.2), rgba("#6B432E", 125), 0.30)
        painter.restore()
        tracer(toit, "#66402D", 0.48)
        ligne(4, 64, 44, 64, rgba("#F5D58C", 190), 0.40)
        ligne(23, 43, 23, 39.5, bois, 0.65)
        ligne(20.5, 40.5, 25.5, 40.5, bois_clair, 0.45)

        # Poteaux sculptés et frise rouge, noire et or.
        for x in (10.5, 37.5):
            ligne(x, 61, x, 80, bois, 1.25)
            ligne(x + 0.25, 62, x + 0.25, 79, bois_clair, 0.30)
            for y in (64, 69, 74):
                losange(x, y, 1.0, or_)
                losange(x, y, 0.48, rouge_sombre)
        for i in range(9):
            x = 7 + i * 4.1
            remplir(poly([(x, 64.5), (x + 1.3, 66.2), (x + 2.6, 64.5)]), rouge if i % 2 else noir)
        # Petit panneau tissé sur le mur, en écho au textile du premier plan.
        panneau = poly([(29, 72), (35, 72), (35, 77), (29, 77)])
        remplir(panneau, "#D7B77A")
        for x, y, c in ((31, 74, rouge), (33, 74, noir), (31, 76, noir), (33, 76, or_)):
            losange(x, y, 0.75, c)

    # 1.7 -- Pirogue à balancier -----------------------------------------------

    def pirogue():
        painter.save()
        painter.translate(3, -3)
        # Reflet et sillage.
        ovale(54, 77, 21, 2.0, rgba("#063F59", 90))
        for x, y, l in ((34, 77, 12), (62, 78, 14), (43, 80, 9)):
            tracer(arc(x, y, x + l / 2, y - 0.8, x + l, y), rgba("#D8FFF1", 150), 0.36)

        # Flotteur et traverses de balancier.
        for x, y, fx, fy in ((46, 71, 40, 79), (63, 70, 70, 78)):
            ligne(x, y, fx, fy, bois, 0.75)
            ligne(x + 0.2, y - 0.2, fx + 0.2, fy - 0.2, bois_clair, 0.25)
        flotteur = forme(
            (35, 78.5),
            (41, 77.5, 62, 77.5, 75, 78.2),
            (68, 80.0, 43, 80.2, 35, 78.5),
        )
        remplir(flotteur, degrade(0, 77, 0, 81, (0.0, bois_clair), (1.0, bois)))
        tracer(arc(36, 78.7, 54, 80.2, 74, 78.4), rgba("#F2C17B", 190), 0.35)

        # Coque peinte : rouge, liseré ocre et intérieur sombre.
        coque = forme(
            (39, 67.5),
            (45, 71.5, 61, 72.5, 72, 66.5),
            (69, 73.5, 59, 76, 49, 75.5),
            (43, 75, 40, 72, 39, 67.5),
        )
        remplir(coque, degrade(0, 67, 0, 76, (0.0, "#D85A3E"), (0.48, rouge_sombre), (1.0, "#4A2930")))
        painter.save()
        painter.setClipPath(coque, Qt.ClipOperation.IntersectClip)
        painter.fillRect(QRectF(37, 71.5, 38, 2.0), QColor(or_))
        painter.fillRect(QRectF(37, 73.7, 38, 1.0), QColor(noir))
        for x in (44, 49, 60, 65):
            losange(x, 72.5, 0.85, blanc)
        painter.restore()
        remplir(
            forme(
                (42, 67.8),
                (49, 69.5, 62, 69.5, 69, 66.8),
                (62, 68.5, 49, 68.5, 42, 67.8),
            ),
            "#3A2730",
        )
        tracer(coque, rgba("#F2C17B", 220), 0.42)
        ligne(39.5, 67.8, 72, 66.7, or_, 0.55)

        # Deux rameurs, dont un debout qui pagaye.
        for x, y, debout in ((51, 65.5, True), (62, 66.5, False)):
            peau = "#9A5B3D"
            if debout:
                disque(x, y - 3.0, 0.95, peau)
                ligne(x, y - 2.1, x - 0.5, y + 2.0, peau, 1.35)
                ligne(x - 0.5, y - 0.8, x + 2.0, y + 0.2, peau, 0.75)
                ligne(x - 0.5, y + 1.8, x - 2.0, y + 4.0, peau, 0.70)
                ligne(x - 0.5, y + 1.8, x + 1.5, y + 3.8, peau, 0.70)
                ligne(x + 1.5, y - 1.8, x + 10.0, y + 12.0, bois, 0.42)
                ovale(x + 10.4, y + 12.8, 0.75, 1.55, bois_clair)
            else:
                disque(x, y - 2.0, 0.85, peau)
                ligne(x, y - 1.2, x, y + 1.5, peau, 1.25)
                ligne(x - 0.5, y - 0.3, x + 2.0, y + 0.5, "#E7C28B", 0.85)
                ligne(x + 1.5, y - 1.0, x + 5.0, y + 7.0, bois, 0.35)
        # Liseré de lumière sur les épaules.
        ligne(50.2, 62.8, 51.8, 63.2, rgba("#FFD18A", 190), 0.25)
        ligne(61.4, 64.8, 62.8, 65.2, rgba("#FFD18A", 170), 0.23)
        painter.restore()

    # 1.8 -- Rivage, sentier et textile tais -----------------------------------

    def rivage():
        terre = forme(
            (-5, 79),
            (12, 77, 28, 81, 43, 82),
            (60, 83, 76, 78, 105, 77),
            (105, 105),
            (-5, 105),
        )
        remplir(
            terre,
            degrade(
                0,
                77,
                0,
                103,
                (0.0, "#E7C88E"),
                (0.35, "#C5A56C"),
                (0.72, "#7D8750"),
                (1.0, "#405C3D"),
            ),
        )
        cote = forme(
            (-5, 79),
            (12, 77, 28, 81, 43, 82),
            (60, 83, 76, 78, 105, 77),
            ferme=False,
        )
        tracer(cote, rgba("#F4FFF1", 210), 0.60)
        tracer(cote.translated(0, 1.0), rgba("#8FC9B4", 160), 0.65)

        # Sentier de corail concassé qui relie la maison au premier plan.
        sentier = poly([(25, 78), (32, 78), (49, 103), (29, 103)])
        remplir(sentier, degrade(0, 78, 0, 103, (0.0, "#EAD7AE"), (1.0, "#A58C72")))
        alea = random.Random(2352)
        painter.save()
        painter.setClipPath(terre, Qt.ClipOperation.IntersectClip)
        for _ in range(nombre(420 if detail else 130)):
            x, y = alea.uniform(-1, 101), alea.uniform(79, 101)
            if sentier.contains(QPointF(x, y)):
                ovale(x, y, 0.28, 0.15, rgba(alea.choice(("#FFF3D6", "#8A7159")), 170))
            else:
                h = 0.4 + (y - 77) * 0.05
                ligne(
                    x,
                    y,
                    x + alea.uniform(-0.4, 0.4),
                    y - h,
                    rgba(alea.choice(("#C6D36A", "#2F5A2A", "#7DA23D")), 180),
                    0.16,
                )
        painter.restore()

        # Rochers coralliens à droite.
        for x, y, rx, ry, c in (
            (82, 88, 6.0, 3.0, "#8E8A78"),
            (91, 91, 5.0, 2.6, "#A39A82"),
            (98, 86, 4.0, 2.2, "#716F65"),
        ):
            ovale(x + 0.5, y + 1.0, rx, ry * 0.65, rgba("#173C35", 100))
            ovale(x, y, rx, ry, c)
            tracer(arc(x - rx * 0.7, y - 0.2, x, y - ry * 0.8, x + rx * 0.7, y - 0.2), rgba("#E2D2AE", 150), 0.35)

        # Textile tais suspendu sur un métier à tisser : le cadre, la navette
        # et les franges le distinguent du sentier et des rochers.
        painter.save()
        painter.translate(16, 90)
        painter.scale(0.82, 0.82)
        painter.translate(-16, -90)
        for x in (2, 30):
            ligne(x, 80, x, 100, bois, 1.0)
            ligne(x + 0.25, 81, x + 0.25, 99, bois_clair, 0.28)
        ligne(0, 82, 32, 82, bois, 0.90)
        ligne(0.5, 81.7, 31.5, 81.7, bois_clair, 0.28)
        tissu = forme(
            (3, 83),
            (10, 84, 21, 82, 29, 83),
            (30, 87, 27, 92, 29, 96),
            (24, 98, 20, 96, 16, 98),
            (10, 100, 7, 97, 3, 99),
            (2, 94, 4, 88, 3, 83),
        )
        painter.save()
        painter.translate(0.8, 1.0)
        remplir(tissu, rgba("#102E2C", 120))
        painter.restore()
        remplir(
            tissu,
            degrade(0, 82, 0, 100, (0.0, "#E7CC9C"), (1.0, "#B48A5C")),
        )
        painter.save()
        painter.setClipPath(tissu, Qt.ClipOperation.IntersectClip)
        # Plis verticaux et trame fine : le tissu ne doit pas ressembler à un sol.
        for x in (7, 13, 19, 25):
            tracer(arc(x, 84, x - 1.0, 91, x + 0.5, 99), rgba("#8C6440", 105), 0.25)
        alea = random.Random(2353)
        for _ in range(nombre(220 if detail else 80)):
            x, y = alea.uniform(2, 30), alea.uniform(83, 100)
            ligne(x, y, x + alea.uniform(0.3, 1.4), y + alea.uniform(-0.15, 0.15), rgba(alea.choice(("#FFF0CE", "#8C6440")), 90), 0.13)
        for y in (86, 96):
            ligne(2, y, 30, y - 1, "#3A1E14", 0.42)
            for i in range(8):
                x = 2 + i * 3.5
                remplir(poly([(x, y + 1.8), (x + 1.4, y), (x + 2.8, y + 1.8)]), "#5A2C1A" if i % 2 else noir)
        for x, y, c in (
            (7, 90, rouge),
            (14, 90, noir),
            (21, 90, or_),
            (10, 93, noir),
            (18, 93, rouge),
            (25, 93, or_),
        ):
            losange(x, y, 1.35, c)
            losange(x, y, 0.52, blanc if c != blanc else rouge)
        painter.restore()
        tracer(tissu, rgba("#8B6246", 170), 0.40)
        # Franges courtes et séparées, visibles sous l'ourlet ondulé.
        for i in range(10):
            x = 4 + i * 2.5
            y = 97.5 + 0.65 * math.sin(i * 1.4)
            ligne(x, y, x - 0.35, min(100, y + 2.2), rgba("#E7CC9C", 220), 0.28)
            ligne(x + 0.4, y, x + 0.15, min(100, y + 1.8), rgba("#8C6440", 150), 0.18)
        # Base du métier et navette posé sur le tissu : lecture immédiate
        # même lorsque l'icône est réduite à 64 pixels.
        ligne(1, 99, 31, 99, bois, 0.80)
        ligne(2, 99.4, 30, 99.4, bois_clair, 0.22)
        navette = forme(
            (11, 91),
            (15, 89.8, 20, 90.2, 22, 91),
            (20, 92, 15, 92.2, 11, 91),
        )
        remplir(navette, "#6B3B2E")
        tracer(navette, bois_clair, 0.25)
        ligne(13, 91, 20, 91, or_, 0.25)
        painter.restore()

    # 1.9 -- Flore et cacatoès --------------------------------------------------

    def frangipani(x, y, e=1.0):
        lueur(x + 0.5, y + 1.0, 5.0 * e, 3.5 * e, "#102E2C", 100)
        for i in range(5):
            painter.save()
            painter.translate(x, y)
            painter.rotate(i * 72 + 12)
            petale = forme(
                (0, 0),
                (-1.0 * e, -1.2 * e, -0.8 * e, -3.0 * e, 0.2 * e, -3.2 * e),
                (1.0 * e, -2.8 * e, 0.8 * e, -1.0 * e, 0, 0),
            )
            g = QRadialGradient(QPointF(0, 0), 3.2 * e)
            for pos, couleur in ((0.0, "#F29A16"), (0.35, "#FFD84A"), (0.72, "#FFF8E4"), (1.0, "#F1E7DF")):
                g.setColorAt(pos, QColor(couleur))
            remplir(petale, g)
            painter.restore()
        disque(x, y, 0.65 * e, "#F5C84E")

    def cacatoès(x, y, e=1.0):
        """Cacatoès blanc perché sur une branche, tête tournée vers la baie."""
        ligne(x - 10 * e, y + 7 * e, x + 12 * e, y + 2 * e, bois, 0.75 * e)
        ligne(x - 8 * e, y + 6.5 * e, x + 10 * e, y + 2.2 * e, bois_clair, 0.25 * e)
        # Queue et corps.
        for dx in (-1.0, 0.2, 1.2):
            ligne(x + dx * e, y + 2 * e, x + (dx - 2.0) * e, y + 10 * e, blanc, 0.75 * e)
        ovale(x, y, 3.0 * e, 4.2 * e, "#F4F0DF")
        ovale(x - 0.8 * e, y + 0.8 * e, 1.7 * e, 2.8 * e, "#C9CEC3")
        disque(x + 1.8 * e, y - 3.8 * e, 2.0 * e, blanc)
        # Crête, bec et œil.
        for dx, dy in ((-0.8, -1.5), (0.0, -1.8), (0.8, -1.4)):
            tracer(arc(x + 1.8 * e, y - 4.5 * e, x + (1.8 + dx) * e, y + (dy - 5.5) * e, x + (1.8 + dx * 1.3) * e, y + (dy - 4.5) * e), blanc, 0.55 * e)
        remplir(poly([(x + 3.4 * e, y - 4.0 * e), (x + 5.0 * e, y - 3.2 * e), (x + 3.5 * e, y - 2.5 * e)]), "#3B3A38")
        disque(x + 2.4 * e, y - 4.2 * e, 0.38 * e, "#202A2C")
        disque(x + 2.52 * e, y - 4.32 * e, 0.12 * e, blanc)
        for dx in (-0.8, 0.8):
            ligne(x + dx * e, y + 3.5 * e, x + dx * e, y + 5.0 * e, "#8B7255", 0.35 * e)

    def flore():
        # Feuillages qui encadrent la scène sans fermer le décor.
        for x, y, a, l, c in (
            (-2, 101, -62, 15, "#0F3D33"),
            (3, 102, -30, 14, "#17573D"),
            (9, 103, -88, 13, "#237046"),
            (103, 100, -120, 16, "#0F3D33"),
            (99, 103, -92, 15, "#17573D"),
            (94, 103, -145, 13, "#237046"),
            (102, 91, -162, 12, "#1F5230"),
            (88, 104, -68, 12, "#2E6B3A"),
        ):
            feuille(x, y, a, l, c)
        for x, y, e in ((86, 91, 0.85), (95, 96, 0.70), (79, 97, 0.60)):
            ovale(x - 2 * e, y + 2 * e, 2.0 * e, 0.75 * e, "#3B7B4C")
            ovale(x + 2 * e, y + 1.5 * e, 2.0 * e, 0.75 * e, "#62A85B")
            frangipani(x, y, e)
        cacatoès(87, 82, 0.85)

    # 1.10 -- Drapeau du Timor-Leste -------------------------------------------

    def drapeau():
        l, h = 25.0, 12.5
        painter.save()
        painter.translate(4, 4)
        ombre = QPainterPath()
        ombre.addRoundedRect(QRectF(0.8, 1.0, l, h), 0.8, 0.8)
        remplir(ombre, rgba("#102E46", 75))
        cadre = QPainterPath()
        cadre.addRoundedRect(QRectF(0, 0, l, h), 0.8, 0.8)
        painter.setClipPath(cadre, Qt.ClipOperation.IntersectClip)
        painter.fillRect(QRectF(0, 0, l, h), QColor(rouge))

        # Triangle noir bordé d'or, puis étoile blanche à cinq branches.
        remplir(poly([(0, 0), (17.0, h / 2), (0, h)]), QColor(or_))
        remplir(poly([(0, 0), (14.2, h / 2), (0, h)]), QColor(noir))
        cx, cy = 6.3, h / 2
        points = []
        for i in range(10):
            r = 2.65 if i % 2 == 0 else 1.10
            a = -math.pi / 2 + i * math.pi / 5
            points.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        remplir(poly(points), QColor(blanc))

        # Plis très discrets du tissu.
        plis = degrade(
            0,
            0,
            l,
            2,
            (0.0, rgba("#000000", 0)),
            (0.3, rgba("#FFFFFF", 28)),
            (0.52, rgba("#000000", 32)),
            (0.75, rgba("#FFFFFF", 24)),
            (1.0, rgba("#000000", 45)),
        )
        painter.fillRect(QRectF(0, 0, l, h), QBrush(plis))
        tracer(cadre, rgba("#FFF1D6", 190), 0.35)
        painter.restore()

    # 1.11 -- Composition générale ---------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        montagnes()
        mer()
        cristo_rei()
        palmier((1, 82), (3, 58), (12, 35), 18, sombre=False)
        palmier((103, 84), (101, 61), (97, 39), 15, sombre=False)
        maison()
        rivage()
        pirogue()
        flore()

        # Léger vignettage pour donner de la profondeur sans fermer le décor.
        bords = QRadialGradient(QPointF(50, 45), 76)
        bords.setColorAt(0.58, rgba("#102C3C", 0))
        bords.setColorAt(1.0, rgba("#102C3C", 42))
        painter.fillRect(QRectF(0, 0, 100, 100), QBrush(bords))
        if avec_drapeau:
            drapeau()
    finally:
        painter.restore()
