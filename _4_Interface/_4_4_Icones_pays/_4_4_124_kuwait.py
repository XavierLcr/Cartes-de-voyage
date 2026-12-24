################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.124 – Koweït                                                             #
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


def draw_kuwait_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Dessine le Koweït dans une zone locale de 100 x 100.

    Les tours du Koweït au crépuscule, sur leur presqu'île : sphères couvertes
    de pastilles émaillées bleues et vertes, flèche élancée. De l'autre côté de
    la baie, la ligne des gratte-ciel (tour Al Hamra, tour de la Libération) ;
    sur le Golfe, des boutres ; au premier plan, la corniche et ses palmiers.

    La construction est entièrement vectorielle. Les textures et les menus
    détails s'adaptent à la taille de l'icône.
    """

    densite = max(0.25, min(1.0, taille / 380))

    HORIZON = 66.0
    QUAI = 74.0  # pied commun des trois tours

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

    # 1.2 -- Ciel du crépuscule ------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, HORIZON),
            degrade(
                0,
                HORIZON,
                "#141F45",
                "#32386B",
                "#7A5284",
                "#D56F78",
                "#F6A668",
                "#FFD38A",
            ),
        )
        alea = random.Random(1240)
        for _ in range(int(90 * densite) + 15):
            y = alea.uniform(1, 30)
            r = alea.uniform(0.07, 0.2)
            ovale(alea.uniform(1, 99), y, r, r, rgba("#FFF4D8", int(230 - y * 6)))

        # Croissant de lune : un disque auquel on retranche un second disque.
        lune, masque = QPainterPath(), QPainterPath()
        lune.addEllipse(QPointF(840, 110), 36, 36)
        masque.addEllipse(QPointF(856, 100), 33, 33)
        painter.save()
        painter.scale(0.1, 0.1)
        remplir(lune.subtracted(masque), "#FFF0C8")
        painter.restore()

        halo(83, 55, 36, 22, rgba("#FFD27A", 170))
        ovale(83, 55, 6.0, 6.0, "#FFE7A8")
        for x, y, l, e, couleur in (
            (-10, 33, 44, 1.7, "#66487A"),
            (60, 26, 50, 2.0, "#5C467C"),
            (-6, 47, 36, 1.3, "#B96478"),
            (66, 42, 42, 1.5, "#B96478"),
            (4, 57, 30, 1.0, "#E68A6E"),
        ):
            nuage = courbe(
                (x, y),
                (x + l * 0.2, y - e * 1.4, x + l * 0.6, y - e, x + l, y),
                (x + l * 0.7, y + e * 0.35, x + l * 0.3, y + e * 0.4, x, y),
            )
            remplir(nuage, couleur)
            remplir(nuage.subtracted(nuage.translated(0, -0.45)), rgba("#FFC48A", 170))

    def faucon(x, y, e):
        painter.save()
        painter.translate(x, y)
        painter.scale(e, e)
        for sens in (-1, 1):
            remplir(
                courbe(
                    (0, -0.6),
                    (sens * 3, -3.6, sens * 6, -3.2, sens * 10, -1.2),
                    (sens * 6.5, -1.4, sens * 4, -0.4, sens * 3, 0.4),
                    (sens * 2, 1.0, sens * 1, 1.0, 0, 1.2),
                ),
                "#2A2038",
            )
        remplir(
            poly((-0.8, 0.8), (-1.5, 3.6), (0, 3.1), (1.5, 3.6), (0.8, 0.8)), "#2A2038"
        )
        ovale(0, 0.2, 1.0, 1.9, "#3B2C42")
        ovale(0, -1.6, 0.85, 0.85, "#3B2C42")
        painter.restore()

    # 1.3 -- Ville de l'autre côté de la baie ---------------------------------

    def immeuble(x, largeur, hauteur, graine, couleur):
        alea = random.Random(graine)
        haut = HORIZON - hauteur
        remplir(rect(x, haut, largeur, hauteur), couleur)
        remplir(rect(x, haut, largeur, 0.4), rgba("#FFB98A", 180))
        colonnes = max(1, int((largeur - 0.4) / 1.0))
        marge = (largeur - colonnes * 1.0 + 0.55) / 2  # grille centrée
        for c in range(colonnes):
            for r in range(int((hauteur - 1.2) / 1.3)):
                if alea.random() < 0.55:
                    remplir(
                        rect(x + marge + c * 1.0, haut + 1.0 + r * 1.3, 0.45, 0.6),
                        rgba(
                            alea.choice(("#FFE3A0", "#FFD070", "#BFE4F0")),
                            alea.randint(120, 235),
                        ),
                    )

    def ville():
        alea = random.Random(1241)
        x = -1.0
        while x < 101:
            largeur = alea.uniform(2.4, 5.0)
            immeuble(x, largeur, alea.uniform(3.0, 8.0), 1242 + int(x * 3), "#594265")
            x += largeur
        for i, (x, largeur, hauteur) in enumerate(
            ((2, 4.2, 12), (8, 3.6, 16), (15, 5.0, 10), (73, 4.0, 14), (95, 3.8, 15))
        ):
            immeuble(x, largeur, hauteur, 1250 + i, "#3A3057")

        # Tour Al Hamra : silhouette effilée et entaille en hélice.
        hamra = courbe(
            (86.0, HORIZON),
            (86.8, 56, 87.0, 46, 86.8, 38),
            (88.5, 37.2, 90.5, 37.2, 91.6, 38.6),
            (91.4, 48, 92.2, 58, 93.0, HORIZON),
        )
        remplir(hamra, degrade(37, HORIZON, "#8D7BA0", "#4B3D68", "#342B50"))
        arc(90.8, 38.6, 85.8, 50, 91.4, HORIZON, "#FFD9A0", 0.6)
        for k in range(20):
            y = 40 + k * 1.3
            ligne(87.4, y, 89.0, y, rgba("#FFE3A0", 150), 0.22)

        # Tour de la Libération : fût, plateau et antenne sur le même axe.
        axe = 78.6
        remplir(
            poly(
                (axe - 1.1, HORIZON),
                (axe - 0.4, 44),
                (axe + 0.4, 44),
                (axe + 1.1, HORIZON),
            ),
            "#40345C",
        )
        ovale(axe, 48.0, 2.6, 0.9, "#54456F")
        ovale(axe, 45.6, 1.3, 0.7, "#54456F")
        ligne(axe - 2.2, 48.0, axe + 2.2, 48.0, "#FFE3A0", 0.25)
        ligne(axe, 44, axe, 35.5, "#40345C", 0.4)
        ovale(axe, 35.5, 0.4, 0.4, "#FF6B5E")

    # 1.4 -- Golfe, reflets et boutres -----------------------------------------

    def golfe():
        remplir(
            rect(-2, HORIZON, 104, 24),
            degrade(HORIZON, 90, "#E89C78", "#8A6A8E", "#374A74", "#18304F"),
        )
        alea = random.Random(1243)
        for _ in range(int(230 * densite) + 30):
            y = alea.uniform(HORIZON + 0.4, 89)
            x = alea.uniform(-2, 100)
            l = alea.uniform(0.5, 1.2) + (y - HORIZON) * 0.1
            ligne(
                x,
                y,
                x + l,
                y,
                rgba(
                    alea.choice(("#FFD9A0", "#F29C8A", "#101F3C", "#8FB4D0")),
                    alea.randint(70, 190),
                ),
                0.24,
            )
        # Reflets placés à l'aplomb des tours, du soleil et de la ville.
        for axe, demi, couleur in (
            (45, 4.0, "#9FE0DC"),
            (63, 3.2, "#9FE0DC"),
            (32, 1.0, "#FFF0D0"),
            (83, 5.0, "#FFD27A"),
            (10, 2.0, "#FFD27A"),
        ):
            for k in range(16):
                y = (
                    QUAI + 4 + k * 0.85
                    if axe < 70 and axe > 20
                    else HORIZON + 1 + k * 1.1
                )
                l = demi * alea.uniform(0.35, 1.0)
                d = alea.uniform(-0.8, 0.8)
                ligne(
                    axe - l + d,
                    y,
                    axe + l + d,
                    y,
                    rgba(couleur, max(25, 180 - k * 10)),
                    0.32,
                )

    def boutre(x, y, e):
        painter.save()
        painter.translate(x, y)
        painter.scale(e, e)
        arc(-9, 2.9, 0, 3.8, 10, 2.9, "#BFD8E8", 0.35)
        ligne(0.6, 0, 0.6, -13.5, "#3A2420", 0.5)
        voile = courbe(
            (-6.5, -4.0),
            (-2, -8, 3, -12, 7.0, -15.5),
            (6.0, -10, 6.6, -6, 5.0, -1.8),
            (1, -2.6, -3, -3.2, -6.5, -4.0),
        )
        remplir(voile, degrade(-15, -2, "#FFF0D4", "#E9C49C", "#B98E7C"))
        for k in (0.3, 0.55, 0.8):
            arc(-6.5 + 11.5 * k, -4.0 + 2.2 * k, 3.5, -8.0, 7.0, -15.5, "#B58C74", 0.15)
        ligne(-7.2, -3.4, 7.6, -16.1, "#3A2420", 0.45)
        coque = courbe(
            (-9.5, -1.8),
            (-7, 2.2, -4, 3.0, 0, 3.0),
            (4, 3.0, 7.5, 1.6, 10.5, -3.4),
            (6, -0.6, 2, 0.1, -3, 0),
            (-6, -0.1, -8, -0.9, -9.5, -1.8),
        )
        remplir(coque, degrade(-3, 3, "#8A4E34", "#5A3028", "#35202A"))
        arc(-9.5, -1.8, 0, 1.6, 10.5, -3.4, "#E3A667", 0.35)
        arc(-7.5, 0.6, 0, 2.6, 8.0, 0.2, "#2A1820", 0.25)
        painter.restore()

    # 1.5 -- Presqu'île et tours du Koweït -------------------------------------

    def presquile():
        remplir(
            courbe(
                (17, QUAI + 2.6),
                (22, QUAI - 1.2, 30, QUAI - 0.8, 46, QUAI - 0.8),
                (62, QUAI - 0.8, 72, QUAI - 1.2, 78, QUAI + 2.6),
                (64, QUAI + 4.4, 32, QUAI + 4.4, 17, QUAI + 2.6),
            ),
            degrade(QUAI - 1, QUAI + 4, "#C9A27E", "#8E6A62", "#4A3A4C"),
        )
        alea = random.Random(1244)
        for _ in range(int(90 * densite) + 20):
            x = alea.uniform(20, 75)
            ovale(
                x,
                QUAI + alea.uniform(1.6, 3.2),
                alea.uniform(0.4, 1.1),
                0.4,
                alea.choice(("#6E5360", "#B59079", "#4E3C4C")),
            )
        for x in (21, 26.5, 38, 54, 71.5):
            palmier(x, QUAI + 0.6, 5.0, 0.4, int(x * 7))

    def fleche(axe, haut, demi):
        """Fût de béton effilé, centré sur son axe, éclairé par la droite."""
        remplir(poly((axe - demi, QUAI), (axe - 0.18, haut), (axe, QUAI)), "#B7ADC0")
        remplir(
            poly(
                (axe, QUAI), (axe - 0.02, haut), (axe + 0.18, haut), (axe + demi, QUAI)
            ),
            "#F5DCC4",
        )
        ligne(axe, haut, axe, haut - 2.4, "#F5DCC4", 0.22)
        ovale(axe, haut - 2.4, 0.35, 0.35, "#FF6B5E")

    def sphere(x, y, r, graine):
        """Sphère couverte de pastilles émaillées disposées en parallèles."""
        alea = random.Random(graine)
        boule = QPainterPath()
        boule.addEllipse(QPointF(x, y), r, r)
        remplir(boule, "#2C5F74")

        painter.save()
        painter.setClipPath(boule, Qt.ClipOperation.IntersectClip)
        rangs = max(9, int(r * 1.9))
        pas = math.pi / rangs
        teintes = ("#1E7FA8", "#35A7B5", "#6FC7B4", "#2C8C7A", "#BFD9CE", "#2561A0")
        for i in range(rangs):
            latitude = -math.pi / 2 + (i + 0.5) * pas
            n = max(4, int(2 * math.pi * math.cos(latitude) / pas))
            for j in range(n):
                longitude = 2 * math.pi * (j + 0.5 * (i % 2)) / n - math.pi
                if abs(longitude) > math.pi / 2:
                    continue
                px = x + r * math.cos(latitude) * math.sin(longitude)
                py = y + r * math.sin(latitude)
                rayon = r * pas * 0.45
                teinte = teintes[(i + j // 2 + alea.randrange(2)) % len(teintes)]
                ovale(px, py, rayon * max(0.25, math.cos(longitude)), rayon, teinte)
        painter.restore()

        volume = QRadialGradient(QPointF(x + r * 0.35, y - r * 0.3), r * 1.5)
        for position, couleur in (
            (0.0, rgba("#FFF0D0", 110)),
            (0.45, rgba("#FFF0D0", 0)),
            (1.0, rgba("#0B1730", 190)),
        ):
            volume.setColorAt(position, couleur)
        remplir(boule, volume)
        arc(
            x + r * 0.35,
            y - r * 0.9,
            x + r * 1.05,
            y - r * 0.3,
            x + r * 0.92,
            y + r * 0.4,
            "#FFD9B0",
            0.35,
        )

    def collerette(x, y, demi):
        remplir(
            poly(
                (x - demi, y),
                (x + demi, y),
                (x + demi * 0.7, y + 1.1),
                (x - demi * 0.7, y + 1.1),
            ),
            "#E8D3C4",
        )
        ligne(x - demi, y, x + demi, y, "#FFF0DC", 0.3)

    def tours():
        # Aiguille porte-projecteurs.
        fleche(32, 37, 1.3)
        for k in range(8):
            y = 47 + k * 2.6
            ovale(32, y, 0.45, 0.3, "#FFF3C0")
            halo(32, y, 2.0, 0.9, rgba("#FFE9A0", 120))

        # Tour principale : grande sphère-réservoir et belvédère tournant.
        fleche(45, 9, 2.6)
        sphere(45, 47, 10.0, 1245)
        collerette(45, 56.4, 3.4)
        sphere(45, 28.5, 5.0, 1246)
        collerette(45, 33.1, 1.9)
        for k in range(-4, 5):
            x = 45 + 4.7 * math.sin(k * 0.3)
            remplir(rect(x - 0.3, 28.1, 0.6 * math.cos(k * 0.3), 0.8), "#FFE9A8")

        # Seconde tour-réservoir.
        fleche(63, 24, 2.0)
        sphere(63, 47, 8.0, 1247)
        collerette(63, 54.4, 2.8)

    # 1.6 -- Corniche et palmiers ----------------------------------------------

    def palmier(x, pied, hauteur, epaisseur, graine):
        alea = random.Random(graine)
        cx, cy = x + alea.uniform(-0.6, 0.6), pied - hauteur
        arc(
            x,
            pied,
            x + (x - cx),
            pied - hauteur * 0.5,
            cx,
            cy,
            "#4A2E2C",
            epaisseur * 1.6,
        )
        e = min(1.5, hauteur / 14)
        for k in range(1, 8):
            y = pied - hauteur * k / 9
            ligne(
                x - epaisseur * 0.6,
                y,
                x + epaisseur * 0.6,
                y - 0.2 * e,
                rgba("#C98A5C", 170),
                0.3 * e,
            )
        for dx, dy in (
            (-7, 1.5),
            (-6, -2.6),
            (-2.8, -4.6),
            (1.8, -4.8),
            (5.6, -3.0),
            (7.2, 1.0),
            (-3, 3),
            (3.4, 3),
        ):
            bx, by = cx + dx * e, cy + dy * e
            mx, my = cx + dx * e * 0.5, cy + (dy - 4.2) * e
            arc(cx, cy, mx, my, bx, by, "#1F4A3A", 0.65 * e)
            for k in range(1, 9):
                t = k / 9
                px = (1 - t) ** 2 * cx + 2 * (1 - t) * t * mx + t**2 * bx
                py = (1 - t) ** 2 * cy + 2 * (1 - t) * t * my + t**2 * by
                for s in (-1, 1):
                    ligne(
                        px,
                        py,
                        px + s * 0.6 * e + dx * e * 0.1,
                        py + 1.7 * e * (1 - t * 0.4),
                        "#2F6144" if s < 0 else "#4F7E48",
                        0.28 * e,
                    )
        for dx in (-0.7, 0.1, 0.8):
            ovale(cx + dx * e, cy + 0.9 * e, 0.55 * e, 0.75 * e, "#C9792F")

    def corniche():
        bord = 89.0
        remplir(
            rect(-2, bord, 104, 13), degrade(bord, 101, "#C8A58C", "#8F6F70", "#53424F")
        )
        # Dallage en perspective : les joints fuient vers un même point.
        for k in range(-12, 13):
            ligne(
                50 + k * 5.0, bord + 1.6, 50 + k * 9.6, 101, rgba("#3E2F40", 140), 0.25
            )
        for y in (92.4, 95.8, 100):
            ligne(-2, y, 102, y, rgba("#3E2F40", 140), 0.25)
        remplir(rect(-2, bord - 0.6, 104, 1.8), "#E6CBB0")
        ligne(-2, bord + 1.3, 102, bord + 1.3, "#5A4352", 0.45)
        # Garde-corps et lampadaires régulièrement espacés.
        for k in range(35):
            ligne(1 + k * 2.9, bord - 0.6, 1 + k * 2.9, bord - 3.4, "#2E2438", 0.35)
        ligne(-2, bord - 3.4, 102, bord - 3.4, "#2E2438", 0.55)
        for x in (24, 50, 76):
            ligne(x, bord + 2.6, x, bord - 8, "#2E2438", 0.55)
            ovale(x, bord + 2.6, 1.3, 0.45, "#2E2438")
            halo(x, bord - 8.8, 5.0, 4.0, rgba("#FFD98A", 160))
            ovale(x, bord - 8.8, 0.95, 0.95, "#FFF0B8")
        # Massifs fleuris entre les lampadaires.
        alea = random.Random(1248)
        for x in (37, 63):
            remplir(
                poly((x - 7, 95), (x + 7, 95), (x + 8.2, 98.4), (x - 8.2, 98.4)),
                "#6E4A48",
            )
            for _ in range(int(110 * densite) + 25):
                ovale(
                    x + alea.uniform(-6.6, 6.6),
                    alea.uniform(93.6, 96.6),
                    0.55,
                    0.42,
                    alea.choice(
                        (
                            "#2F6144",
                            "#4F7E48",
                            "#4F7E48",
                            "#E0576B",
                            "#F6C453",
                            "#F4EBDD",
                        )
                    ),
                )
        palmier(4.5, 98, 38, 1.2, 1249)
        palmier(96, 99, 35, 1.1, 1260)

    # 1.7 -- Drapeau koweïtien -------------------------------------------------

    def drapeau():
        painter.save()
        painter.translate(4, 4)
        ombre = QPainterPath()
        ombre.addRoundedRect(QRectF(0.8, 1.0, 22.5, 15.4), 1.45, 1.45)
        remplir(ombre, rgba("#0E1830", 120))
        fond = QPainterPath()
        fond.addRoundedRect(QRectF(0, 0, 22.5, 15.4), 1.35, 1.35)

        painter.save()
        painter.setClipPath(fond, Qt.ClipOperation.IntersectClip)
        for i, couleur in enumerate(("#007A3D", "#FFFFFF", "#CE1126")):
            painter.fillRect(
                QRectF(0, i * 15.4 / 3, 22.5, 15.4 / 3 + 0.05), QColor(couleur)
            )
        # Trapèze noir : ses angles tombent sur les limites des bandes.
        remplir(
            poly((0, 0), (5.8, 15.4 / 3), (5.8, 2 * 15.4 / 3), (0, 15.4)), "#111111"
        )
        painter.restore()

        trait(fond, "#F7F0E3", 0.8)
        trait(fond, "#BDA77F", 0.25)
        ligne(1.2, 15.9, 21.3, 15.9, "#D1B77F", 0.42)
        painter.restore()

    # 1.8 -- Composition générale ----------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        faucon(72, 20, 0.85)
        ville()
        golfe()
        presquile()
        tours()
        boutre(15, 81, 0.85)
        boutre(86, 80, 0.6)
        corniche()
        drapeau()
    finally:
        painter.restore()
