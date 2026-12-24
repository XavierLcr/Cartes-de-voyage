################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.259 – Sahara occidental                                                  #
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


def draw_western_sahara_icon(
    painter: QPainter,
    centre: QPointF,
    taille: float,
    avec_drapeau: bool = True,
):
    """
    Dessine le Sahara occidental dans une zone locale de 100 x 100.

    La baie de Dakhla, là où le désert rejoint l'Atlantique : lagune turquoise,
    dune blanche, plateaux tabulaires, barques de pêche et cerf-volant de
    kitesurf. Une caravane de dromadaires suit la crête d'une dune ; au premier
    plan, une khaïma, un acacia du désert et le thé à la menthe sur son tapis.

    La construction est entièrement vectorielle. Les textures et les menus
    détails s'adaptent à la taille de l'icône.
    """

    densite = max(0.25, min(1.0, taille / 380))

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

    def profil(fonction, bas=102):
        """Surface située sous une crête décrite par y = fonction(x)."""
        points = [(x, fonction(x)) for x in range(-2, 103, 2)]
        return poly(*points, (102, bas), (-2, bas))

    def rides(surface, y1, y2, nombre, graine, clair, sombre):
        """Ondulations du sable, limitées à la surface de la dune."""
        alea = random.Random(graine)
        painter.save()
        painter.setClipPath(surface, Qt.ClipOperation.IntersectClip)
        for _ in range(int(nombre * densite) + 12):
            x, y = alea.uniform(-4, 102), alea.uniform(y1, y2)
            l = alea.uniform(2, 7)
            arc(x, y, x + l / 2, y - 0.8, x + l, y + 0.2, sombre, 0.22)
            arc(x, y + 0.35, x + l / 2, y - 0.45, x + l, y + 0.55, clair, 0.22)
        for _ in range(int(nombre * 2 * densite)):
            x, y = alea.uniform(0, 100), alea.uniform(y1, y2)
            ovale(x, y, 0.12, 0.09, alea.choice((clair, sombre)))
        painter.restore()

    # 1.2 -- Ciel atlantique ---------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 52),
            degrade(0, 52, "#1F4E79", "#3F7FA6", "#86B5BF", "#F1D3A2", "#F8B878"),
        )
        halo(73, 28, 34, 24, rgba("#FFE3A8", 165))
        ovale(73, 28, 5.6, 5.6, "#FFF1C8")
        alea = random.Random(2590)
        for x, y, l in (
            (-6, 30, 34),
            (40, 12, 46),
            (68, 39, 38),
            (14, 42, 30),
            (80, 17, 28),
        ):
            for k in range(3):
                xx = x + alea.uniform(-3, 6)
                arc(
                    xx,
                    y + k * 1.1,
                    xx + l * 0.5,
                    y - 1.6 + k * 1.1,
                    xx + l * (0.8 - k * 0.15),
                    y + k * 1.2,
                    rgba("#FFF1DC", 120 - k * 30),
                    0.9 - k * 0.2,
                )
        # Vol de flamants au-dessus de la baie.
        for x, y, e in ((47, 23, 1.0), (52, 26, 0.85), (42, 27, 0.75), (56, 30, 0.65)):
            arc(x - 2 * e, y - e, x - e, y - 1.2 * e, x, y, "#D9727C", 0.45 * e)
            arc(x, y, x + e, y - 1.2 * e, x + 2 * e, y - e, "#D9727C", 0.45 * e)
            ligne(x - 1.6 * e, y + 0.1, x + 1.8 * e, y + 0.1, "#E99A9C", 0.35 * e)

    # 1.3 -- Océan, lagune et plateaux ----------------------------------------

    HORIZON = 48.0

    def mer():
        remplir(
            rect(-2, HORIZON, 104, 26),
            degrade(HORIZON, 74, "#1D5C82", "#2C8C9C", "#55BFB4", "#A9DDC4"),
        )
        alea = random.Random(2591)
        for _ in range(int(220 * densite) + 30):
            y = alea.uniform(HORIZON + 0.5, 68)
            x = alea.uniform(-2, 100)
            l = alea.uniform(0.5, 1.2) + (y - HORIZON) * 0.09
            ligne(
                x,
                y,
                x + l,
                y,
                rgba(
                    alea.choice(("#E9FBF4", "#FFE2A8", "#14506E")),
                    alea.randint(60, 180),
                ),
                0.24,
            )

        # Plateaux tabulaires de la baie, posés sur la ligne d'horizon.
        for x, l, h, graine in ((56, 15, 6.5, 1), (74, 30, 9.0, 2)):
            mesa = poly(
                (x, HORIZON + 1),
                (x + 3, HORIZON - h * 0.45),
                (x + 4, HORIZON - h),
                (x + l - 4, HORIZON - h),
                (x + l - 2.5, HORIZON - h * 0.5),
                (x + l, HORIZON + 1),
            )
            remplir(
                mesa, degrade(HORIZON - h, HORIZON + 1, "#D99A6C", "#A96B59", "#7D5660")
            )
            painter.save()
            painter.setClipPath(mesa, Qt.ClipOperation.IntersectClip)
            for k in range(1, 5):
                y = HORIZON - h + k * h / 5
                ligne(
                    x, y, x + l, y, rgba("#F3C99A" if k % 2 else "#6C4650", 150), 0.35
                )
            hasard = random.Random(graine)
            for _ in range(int(l * 1.5 * densite)):
                xx = hasard.uniform(x, x + l)
                ligne(
                    xx,
                    HORIZON - h + 0.3,
                    xx - 0.3,
                    HORIZON - h + hasard.uniform(1.5, h),
                    rgba("#6C4650", 110),
                    0.25,
                )
            painter.restore()

        # Dune blanche, avec son versant à l'ombre.
        remplir(
            courbe(
                (8, 55),
                (17, 53, 24, 43, 32, 41.5),
                (35, 46, 45, 53, 56, 55),
                (42, 57, 22, 57, 8, 55),
            ),
            degrade(41, 56, "#FFF4DA", "#F2D9AC"),
        )
        remplir(
            courbe(
                (32, 41.5),
                (35, 46, 45, 53, 56, 55),
                (48, 56, 40, 56, 34, 55.6),
                (38, 52, 31, 46, 32, 41.5),
            ),
            "#D2B390",
        )
        arc(8, 55.6, 32, 58, 56, 55.6, "#F4FFFA", 0.45)

    def barque(x, y, e, coque):
        painter.save()
        painter.translate(x, y)
        painter.scale(e, e)
        ligne(-4.5, 1.6, 5.0, 1.6, "#D8F4EC", 0.3)
        remplir(
            courbe(
                (-5, -0.8),
                (-3.6, 1.6, -2, 1.5, 0, 1.5),
                (2.5, 1.5, 4.6, 0.6, 6, -1.8),
                (2, -0.4, -2, -0.3, -5, -0.8),
            ),
            coque,
        )
        arc(-5, -0.8, 0, 0, 6, -1.8, "#FFF4DA", 0.45)
        ligne(-2.5, 0.5, 3.8, 0.3, "#FFFFFF", 0.25)
        painter.restore()

    def kitesurf():
        painter.save()
        painter.translate(48, 4.8)
        for fin in ((34.5, 31.8), (41.5, 31.2)):
            ligne(30.5, 61.2, *fin, rgba("#EAF6F4", 190), 0.14)
        remplir(
            courbe(
                (33, 33), (34, 27.5, 41, 27, 44, 31.5), (40, 29.8, 36, 30.4, 33, 33)
            ),
            "#E2553F",
        )
        arc(34.6, 30.6, 38.5, 27.9, 42.4, 30.2, "#FFD36B", 0.6)
        ligne(27.8, 63.3, 32.2, 63.0, "#F6E7C8", 0.55)
        ligne(29.0, 63.0, 30.0, 61.9, "#26343F", 0.55)
        ligne(31.2, 62.9, 30.0, 61.9, "#26343F", 0.55)
        ligne(30.0, 61.9, 29.4, 60.3, "#26343F", 0.8)
        ovale(29.3, 59.6, 0.6, 0.6, "#26343F")
        for k in range(4):
            arc(
                27.5 - k,
                63.3 + k * 0.2,
                26 - k,
                61.8 + k * 0.4,
                24.8 - k,
                63.4 + k * 0.2,
                rgba("#F2FFFB", 180),
                0.25,
            )
        painter.restore()

    # 1.4 -- Dunes et caravane -------------------------------------------------

    def crete_caravane(x):
        """Crête de la dune moyenne : les dromadaires y posent leurs pieds."""
        return (
            74.0
            - 5.5 * math.exp(-(((x - 40) / 24) ** 2))
            - 9.0 * math.exp(-(((x - 104) / 20) ** 2))
        )

    def dune_moyenne():
        surface = profil(crete_caravane)
        remplir(surface, degrade(64, 92, "#F5C07A", "#E09A58", "#B97048"))
        rides(surface, 70, 90, 130, 2592, rgba("#FFE0AC", 150), rgba("#A9603F", 130))
        crete = QPainterPath(QPointF(-2, crete_caravane(-2)))
        for x in range(0, 103, 2):
            crete.lineTo(x, crete_caravane(x))
        trait(crete, "#FFE4B0", 0.55)

    def dromadaire(x, e, cavalier=False):
        """Dromadaire de profil, marchant vers la gauche sur la crête."""
        sol = crete_caravane(x)
        painter.save()
        painter.translate(x, sol)
        painter.scale(e, e)
        robe, ombre = "#7A452F", "#55302A"
        ovale(0.3, 0.1, 4.6, 0.45, rgba("#6A3A2E", 90))
        for hanche, genou, pied, couleur in (
            (-2.2, -3.4, -2.3, ombre),
            (2.4, 3.9, 3.6, ombre),
            (-1.6, -1.0, -0.9, robe),
            (3.0, 2.6, 2.2, robe),
        ):
            ligne(hanche, -5.2, genou, -2.6, couleur, 0.72)
            ligne(genou, -2.6, pied, -0.25, couleur, 0.52)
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
        ovale(-5.9, -9.6, 0.18, 0.18, "#1F1214")
        arc(3.9, -6.6, 5.1, -5.8, 4.8, -4.0, ombre, 0.4)
        remplir(poly((-1.0, -8.2), (1.9, -8.6), (2.6, -6.4), (-1.6, -6.0)), "#B8433C")
        ligne(-1.3, -6.5, 2.4, -6.9, "#F2C14E", 0.3)
        if cavalier:
            remplir(
                poly((-0.7, -8.6), (0.0, -12.3), (1.1, -12.3), (2.0, -8.6)), "#2F62A8"
            )
            ligne(0.2, -11.4, -1.6, -10.2, "#2F62A8", 0.6)
            ovale(0.55, -13.0, 0.85, 0.85, "#1F3F73")
            ligne(0.1, -13.0, -0.3, -12.9, "#C98F68", 0.45)
        arc(-6.8, -8.9, -5.6, -5.8, -0.9, -7.4, "#3A2226", 0.16)
        painter.restore()

    # 1.5 -- Premier plan : khaïma, acacia et thé ------------------------------

    def crete_avant(x):
        return (
            86.5
            - 3.0 * math.exp(-(((x - 6) / 18) ** 2))
            + 2.0 * math.exp(-(((x - 45) / 20) ** 2))
        )

    def sol_avant():
        surface = profil(crete_avant)
        remplir(surface, degrade(83, 101, "#EFB36C", "#C9814C", "#8E5139"))
        rides(surface, 85, 101, 150, 2593, rgba("#FFD79C", 150), rgba("#7E4433", 130))

    def acacia():
        x, base = 11.0, crete_avant(11.0) + 2.5
        ovale(x + 2, base + 0.3, 9, 1.0, rgba("#5E3328", 110))
        arc(x, base, x + 2.5, base - 6, x - 0.5, base - 11, "#4B2C27", 1.7)
        arc(x + 0.8, base - 4, x + 5, base - 8, x + 6.5, base - 12.5, "#4B2C27", 1.0)
        for x2, y2 in ((-7, -14), (-2.5, -15.5), (3, -15), (8, -14)):
            arc(
                x, base - 10, x + x2 * 0.3, base - 12, x + x2, base + y2, "#4B2C27", 0.6
            )
        alea = random.Random(2594)
        for dx, dy, rx in ((-5.5, -15.0, 5.5), (6.0, -14.6, 5.8), (0.4, -17.0, 7.2)):
            ovale(x + dx, base + dy, rx, 1.7, "#3F5232")
            for _ in range(int(60 * densite) + 8):
                a, d = alea.uniform(0, math.tau), math.sqrt(alea.random())
                ovale(
                    x + dx + math.cos(a) * rx * d,
                    base + dy + math.sin(a) * 1.9 * d,
                    0.55,
                    0.3,
                    alea.choice(("#32452D", "#566A38", "#8A8B45")),
                )

    def khaima():
        sol = 89.0
        ovale(80, sol + 0.4, 19, 1.5, rgba("#5E3328", 120))
        for x1, y1, x2 in (
            (66, 82.5, 59.5),
            (94, 82.5, 99.5),
            (73, 77.5, 63),
            (87, 77.5, 97),
        ):
            ligne(x1, y1, x2, sol, "#5A3A2C", 0.25)
            ligne(x2, sol - 0.8, x2, sol + 0.5, "#4B2C27", 0.5)
        toile = courbe(
            (63, sol),
            (64, 85, 65, 83, 66, 82),
            (70, 81, 72, 78, 73, 76.5),
            (76, 80, 84, 80, 87, 76.5),
            (88, 78, 90, 81, 94, 82),
            (95, 83, 96, 85, 97, sol),
        )
        remplir(toile, degrade(76, sol, "#FFF1D6", "#E6CBA2", "#C4A17C"))
        painter.save()
        painter.setClipPath(toile, Qt.ClipOperation.IntersectClip)
        for x in (68, 73, 80, 87, 92):
            ligne(80, 72, x * 2 - 80, sol + 2, rgba("#9C7A5E", 130), 0.3)
        # Frise bleue géométrique au bas de la toile.
        remplir(rect(62, 84.2, 36, 1.3), "#2F62A8")
        for k in range(24):
            x = 63 + k * 1.5
            remplir(poly((x, 84.3), (x + 0.75, 85.4), (x + 1.5, 84.3)), "#F4EBDD")
        painter.restore()
        for x in (73, 87):
            ligne(x, 76.7, x, 74.3, "#4B2C27", 0.55)
            ovale(x, 74.1, 0.55, 0.55, "#B8433C")
        # Ouverture relevée sur l'intérieur tapissé.
        ouverture = poly((74.5, sol), (77.5, 81.8), (82.5, 81.8), (85.5, sol))
        remplir(ouverture, "#5A2A2C")
        for y, couleur in ((83.6, "#B8433C"), (85.2, "#F2C14E"), (86.8, "#3E7D5A")):
            painter.save()
            painter.setClipPath(ouverture, Qt.ClipOperation.IntersectClip)
            remplir(rect(74, y, 12, 0.8), couleur)
            painter.restore()
        remplir(poly((77.5, 81.8), (74.5, sol), (71.8, 87.6), (75.6, 82.4)), "#FFF1D6")
        remplir(poly((82.5, 81.8), (85.5, sol), (88.2, 87.6), (84.4, 82.4)), "#D9BC93")

    def the():
        # Tapis tissé, en perspective.
        tapis = poly((35, 93), (58, 93), (61, 99), (32, 99))
        remplir(tapis, "#9E3438")
        trait(tapis, "#F2C14E", 0.45)
        trait(
            poly((36.3, 93.9), (56.8, 93.9), (59, 98.1), (34.2, 98.1)), "#F4EBDD", 0.25
        )
        for k in range(7):
            x = 37 + k * 3.1
            remplir(
                poly((x, 97), (x + 1.1, 96.2), (x + 2.2, 97), (x + 1.1, 97.8)),
                "#2F62A8",
            )
        for k in range(20):
            ligne(32.4 + k * 1.49, 99.1, 32.3 + k * 1.49, 100.1, "#F4EBDD", 0.2)
        # Plateau, théière et trois verres de thé à la menthe.
        ovale(47, 95.4, 9.0, 1.8, "#8F9AA0")
        ovale(47, 95.1, 8.4, 1.5, "#DDE3E2")
        arc(39.8, 92.2, 37.8, 90.5, 40.8, 89.4, "#9AA6AC", 0.55)
        remplir(
            courbe(
                (40.4, 95),
                (38.6, 92.6, 39.6, 90.4, 41.4, 90),
                (42.4, 89.6, 43.6, 89.6, 44.6, 90),
                (46.4, 90.4, 47.4, 92.6, 45.6, 95),
            ),
            degrade(90, 95, "#F2F5F4", "#AEB9BD", "#77858C"),
        )
        arc(45.8, 92.6, 47.8, 91.8, 48.6, 89.8, "#AEB9BD", 0.7)
        ovale(43, 89.8, 1.7, 0.55, "#C8D0D2")
        ovale(43, 88.9, 0.55, 0.65, "#77858C")
        for x in (49.4, 51.9, 54.4):
            remplir(
                poly(
                    (x - 0.85, 92.4), (x + 0.85, 92.4), (x + 0.6, 95.3), (x - 0.6, 95.3)
                ),
                rgba("#F4FAF6", 120),
            )
            remplir(
                poly(
                    (x - 0.72, 93.4),
                    (x + 0.72, 93.4),
                    (x + 0.58, 95.1),
                    (x - 0.58, 95.1),
                ),
                "#B9772C",
            )
            ovale(x, 93.4, 0.75, 0.25, "#F6E7C0")
            ligne(x - 0.85, 92.4, x + 0.85, 92.4, "#F2C14E", 0.22)

    def details_sol():
        alea = random.Random(2595)
        # Buissons ras du désert.
        for x, y in ((3, 95), (24, 92), (66, 97), (95, 95), (28, 76), (90, 72)):
            ovale(x, y + 0.2, 2.6, 0.6, rgba("#6A3A2E", 100))
            for _ in range(int(30 * densite) + 8):
                ligne(
                    x + alea.uniform(-0.8, 0.8),
                    y,
                    x + alea.uniform(-2.6, 2.6),
                    y - alea.uniform(0.5, 2.6),
                    alea.choice(("#6E6B38", "#8F8A48", "#54572F")),
                    0.24,
                )
        # Empreintes allant du tapis vers la khaïma.
        for k in range(8):
            t = k / 7
            x = 61 + 16 * t
            y = 96.5 - 6.0 * t + (0.5 if k % 2 else -0.5)
            ovale(x, y, 0.65 - 0.2 * t, 0.3 - 0.08 * t, rgba("#6A3A2E", 160))

    # 1.6 -- Drapeau sahraoui --------------------------------------------------

    def drapeau():
        painter.save()
        painter.translate(4, 4)
        ombre = QPainterPath()
        ombre.addRoundedRect(QRectF(0.8, 1.0, 22.5, 15.4), 1.45, 1.45)
        remplir(ombre, rgba("#1D3045", 105))
        fond = QPainterPath()
        fond.addRoundedRect(QRectF(0, 0, 22.5, 15.4), 1.35, 1.35)

        painter.save()
        painter.setClipPath(fond, Qt.ClipOperation.IntersectClip)
        for i, couleur in enumerate(("#111111", "#FFFFFF", "#007A3D")):
            painter.fillRect(
                QRectF(0, i * 15.4 / 3, 22.5, 15.4 / 3 + 0.05), QColor(couleur)
            )
        remplir(poly((0, 0), (8, 7.7), (0, 15.4)), "#C4111B")
        # Croissant ouvert vers le battant, puis étoile à cinq branches.
        ovale(11.6, 7.7, 2.2, 2.2, "#C4111B")
        ovale(12.4, 7.7, 1.8, 1.8, "#FFFFFF")
        etoile = []
        for k in range(10):
            angle = math.pi + k * math.pi / 5
            r = 1.2 if k % 2 == 0 else 0.46
            etoile.append((13.4 + r * math.cos(angle), 7.7 + r * math.sin(angle)))
        remplir(poly(*etoile), "#C4111B")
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
        mer()
        barque(62, 59, 0.75, "#2F62A8")
        barque(92, 59, 1.0, "#B8433C")
        kitesurf()
        dune_moyenne()
        for i, x in enumerate((24, 37, 50, 63)):
            dromadaire(x, 1.0 - 0.02 * i, cavalier=i == 0)
        sol_avant()
        acacia()
        khaima()
        details_sol()
        the()
        if avec_drapeau:
            drapeau()
    finally:
        painter.restore()
