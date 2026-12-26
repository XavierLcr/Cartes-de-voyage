################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.238 – Tonga                                                              #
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


def draw_tonga_icon(
    painter: QPainter,
    centre: QPointF,
    taille: float,
    avec_ciel: bool = True,
    avec_drapeau: bool = True,
):
    """
    Fin de journée sur Tongatapu : lagon turquoise, récif, va'a à balancier,
    fale à chaume, cérémonie du kava, cocotiers et drapeau tongien.

    La scène est dessinée dans une grille de 100 x 100. Les formes principales
    restent lisibles aux petites tailles ; les textures se densifient avec la
    taille demandée. Toutes les graines sont locales pour un rendu stable.
    """

    detail = taille >= 96
    fin = taille >= 220
    densite = max(0.25, min(1.0, taille / 420))
    HORIZON = 40.0

    # Palette commune : bois, corail, verdure et lumières du Pacifique Sud.
    bois = "#7B4A2E"
    bois_clair = "#C28A50"
    bois_sombre = "#3D2921"
    sable = "#F2D9A7"
    sable_clair = "#FFF0C9"
    vert = "#2E7650"
    vert_clair = "#62A85B"
    vert_sombre = "#174C3D"
    blanc = "#FFF9E9"
    ecume = "#E9FFF5"

    # 1.1 -- Outils de dessin --------------------------------------------------

    def nombre(n):
        """Nombre d'éléments de texture, adapté à la taille de l'icône."""
        return max(4, int(n * densite))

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
            g.setColorAt(
                position, rgba(couleur) if isinstance(couleur, str) else couleur
            )
        return g

    def remplir(path, couleur):
        if isinstance(couleur, str):
            couleur = QColor(couleur)
        painter.fillPath(path, QBrush(couleur))

    def tracer(path, couleur, epaisseur):
        pen = QPen(QColor(couleur) if isinstance(couleur, str) else couleur, epaisseur)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.strokePath(path, pen)
        painter.setPen(Qt.PenStyle.NoPen)

    def ligne(x1, y1, x2, y2, couleur, epaisseur):
        tracer(forme((x1, y1), (x2, y2), ferme=False), couleur, epaisseur)

    def ovale(x, y, rx, ry, couleur):
        path = QPainterPath()
        path.addEllipse(QPointF(x, y), rx, ry)
        remplir(path, couleur)

    def disque(x, y, r, couleur):
        ovale(x, y, r, r, couleur)

    def halo(x, y, rx, ry, couleur, alpha=200):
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
        """Cumulus continu, avec une base plate et des touches illuminées."""
        alea = random.Random(graine)
        jitter = alea.uniform(-0.025, 0.025) * largeur
        contour = forme(
            (cx - largeur * 0.48, base),
            (
                cx - largeur * 0.46, base - hauteur * 0.20,
                cx - largeur * 0.30, base - hauteur * 0.25,
                cx - largeur * 0.23, base - hauteur * 0.48,
            ),
            (
                cx - largeur * 0.18 + jitter, base - hauteur * 0.95,
                cx + largeur * 0.02, base - hauteur * 0.98,
                cx + largeur * 0.10, base - hauteur * 0.52,
            ),
            (
                cx + largeur * 0.22, base - hauteur * 0.82,
                cx + largeur * 0.36, base - hauteur * 0.52,
                cx + largeur * 0.43, base - hauteur * 0.25,
            ),
            (
                cx + largeur * 0.52, base - hauteur * 0.16,
                cx + largeur * 0.50, base,
                cx + largeur * 0.40, base,
            ),
            (
                cx + largeur * 0.12, base + hauteur * 0.12,
                cx - largeur * 0.20, base + hauteur * 0.12,
                cx - largeur * 0.48, base,
            ),
        )
        remplir(
            contour,
            degrade(
                0, base - hauteur, 0, base + hauteur * 0.2,
                (0.0, "#FFF9EC"),
                (0.55, "#F7E7D5"),
                (1.0, "#C9B5B5"),
            ),
        )
        painter.save()
        painter.setClipPath(contour, Qt.ClipOperation.IntersectClip)
        for dx, dy, rx, ry in (
            (-0.23, -0.30, 0.18, 0.24),
            (0.02, -0.48, 0.20, 0.28),
            (0.25, -0.22, 0.16, 0.20),
        ):
            ovale(
                cx + dx * largeur,
                base + dy * hauteur,
                rx * largeur,
                ry * hauteur,
                rgba("#FFFFFF", 62 if detail else 42),
            )
        painter.restore()
        ligne(cx - largeur * 0.43, base + 0.4, cx + largeur * 0.43, base + 0.4,
              rgba("#D5B6A5", 90), 0.35)

    def oiseau(x, y, e, couleur="#344E61"):
        tracer(arc(x - 3 * e, y, x - 1.4 * e, y - 1.8 * e, x, y), couleur, 0.42 * e)
        tracer(arc(x, y, x + 1.4 * e, y - 1.8 * e, x + 3 * e, y), couleur, 0.42 * e)

    # 1.2 -- Ciel --------------------------------------------------------------

    def ciel():
        if not avec_ciel:
            return
        remplir(
            rect(0, 0, 100, HORIZON + 2),
            degrade(
                0,
                0,
                0,
                HORIZON,
                (0.0, "#173E68"),
                (0.28, "#2D7FA4"),
                (0.58, "#70BEC9"),
                (0.82, "#F2D5A4"),
                (1.0, "#F2A573"),
            ),
        )
        halo(79, 19, 29, 25, "#FFE4A0", 190)
        disque(79, 19, 5.4, degrade(0, 13, 24, 25, (0.0, "#FFFBE0"), (1.0, "#FFD06A")))
        if detail:
            for i in range(20):
                a = i * math.pi / 10 + 0.08
                r1, r2 = (7.0, 11.5) if i % 2 else (6.5, 9.0)
                ligne(
                    79 + math.cos(a) * r1,
                    19 + math.sin(a) * r1,
                    79 + math.cos(a) * r2,
                    19 + math.sin(a) * r2,
                    rgba("#FFF4C8", 105),
                    0.32,
                )
        nuage(20, 28, 26, 4.2, 11)
        nuage(54, 19, 22, 3.8, 12)
        nuage(91, 34, 28, 5.0, 13)
        nuage(6, 36, 22, 3.0, 14)
        for x, y, e in ((17, 12, 0.65), (24, 16, 0.45), (64, 12, 0.55), (70, 16, 0.35)):
            oiseau(x, y, e)

    # 1.3 -- Océan, îlots lointains et lagon ----------------------------------

    def ocean():
        remplir(
            rect(0, HORIZON, 100, 100 - HORIZON),
            degrade(
                0,
                HORIZON,
                0,
                100,
                (0.0, "#4BA8B5"),
                (0.22, "#218FA6"),
                (0.55, "#087F98"),
                (1.0, "#075D78"),
            ),
        )
        ligne(0, HORIZON, 100, HORIZON, rgba("#FFE7B0", 180), 0.55)

        # Reflet du soleil : traits qui s'élargissent en approchant du premier plan.
        alea = random.Random(238)
        for i in range(nombre(42)):
            y = alea.uniform(41, 76)
            largeur = 1.0 + (y - 40) * 0.18
            x = 79 - (y - 40) * 0.28 + alea.uniform(-largeur, largeur)
            ligne(
                x - largeur,
                y,
                x + largeur,
                y,
                rgba("#FFE8A6", alea.randint(45, 145)),
                alea.uniform(0.18, 0.48),
            )

        # Vaguelettes régulières et quelques écumes plus marquées.
        for i in range(nombre(105)):
            y = alea.uniform(42, 79)
            x = alea.uniform(-4, 100)
            l = alea.uniform(1.5, 7.0) * (0.65 + (y - 40) / 45)
            couleur = rgba("#D9FFF1", alea.randint(35, 115))
            tracer(arc(x, y, x + l / 2, y - 0.7, x + l, y), couleur, alea.uniform(0.16, 0.38))
        for x, y, l in ((4, 45, 13), (34, 47, 10), (54, 43, 15), (88, 48, 9), (15, 55, 8)):
            tracer(arc(x, y, x + l / 2, y - 1.1, x + l, y), rgba("#E9FFF4", 175), 0.5)

    def ilots():
        # Tongatapu est une île basse : deux reliefs coralliens discrets à l'horizon.
        remplir(
            forme(
                (-5, 42),
                (3, 39, 8, 38.5, 14, 40),
                (20, 37.5, 27, 38.2, 34, 40),
                (40, 39, 45, 40, 49, 42),
                (-5, 42),
            ),
            "#4C8583",
        )
        remplir(
            forme(
                (66, 42),
                (73, 39, 79, 38.5, 85, 40),
                (91, 37.8, 98, 39, 105, 42),
                (66, 42),
            ),
            "#568B88",
        )
        for x, y, e in ((8, 39, 0.42), (17, 38.5, 0.36), (28, 39, 0.32), (78, 39, 0.38), (91, 38.5, 0.42)):
            ligne(x, y + 2, x + 0.3, y - 2.5 * e, "#285E55", 0.35)
            for dx, dy in ((-1.5, -0.3), (1.4, -0.5), (-0.8, -1.4), (1.0, -1.5)):
                tracer(arc(x + 0.3, y - 2.5 * e, x + dx * e, y - 3.5 * e, x + dx * 1.8 * e, y - 2.5 * e + dy), "#285E55", 0.3)

    def corail(x, y, e, couleur):
        """Petit corail ramifié, visible sous la surface du lagon."""
        for dx, dy in ((-1.8, -2.8), (-0.5, -4.0), (1.1, -3.2), (2.0, -1.8)):
            ligne(x, y, x + dx * e, y + dy * e, couleur, 0.65 * e)
            ligne(x + dx * e * 0.55, y + dy * e * 0.55,
                  x + (dx + (0.8 if dx < 0 else -0.8)) * e,
                  y + (dy - 1.0) * e, couleur, 0.42 * e)
        ovale(x, y, 1.1 * e, 0.55 * e, rgba(couleur, 180))

    def poisson(x, y, e, sens=1, couleur="#F4C66A"):
        ovale(x, y, 2.0 * e, 0.85 * e, rgba(couleur, 205))
        remplir(
            poly([(x - sens * 1.6 * e, y), (x - sens * 3.0 * e, y - 1.1 * e),
                  (x - sens * 3.0 * e, y + 1.1 * e)]),
            rgba(couleur, 205),
        )
        disque(x + sens * 1.1 * e, y - 0.18 * e, 0.22 * e, "#173E50")

    def tortue(x, y, e):
        """Tortue verte dans le lagon, avec ses quatre nageoires."""
        for dx, dy, rx, ry in ((-1.7, -1.0, 1.5, 0.55), (1.4, -1.1, 1.5, 0.55),
                               (-1.5, 1.0, 1.4, 0.5), (1.4, 1.0, 1.4, 0.5)):
            ovale(x + dx * e, y + dy * e, rx * e, ry * e, rgba("#5C9B78", 210))
        ovale(x, y, 2.5 * e, 1.8 * e, rgba("#397C66", 235))
        ovale(x - 0.3 * e, y - 0.35 * e, 1.8 * e, 1.1 * e, rgba("#75A96F", 220))
        for dx in (-1.1, 0.0, 1.1):
            ligne(x + dx * e, y - 1.3 * e, x + dx * e, y + 1.3 * e,
                  rgba("#285E55", 170), 0.25 * e)
        disque(x + 2.8 * e, y - 0.2 * e, 0.75 * e, rgba("#6FA47B", 235))
        disque(x + 3.05 * e, y - 0.42 * e, 0.13 * e, "#173E50")

    def lagon():
        # Bancs de sable et herbiers sous l'eau, en transparence.
        remplir(
            forme(
                (-5, 49),
                (12, 45, 24, 47, 35, 51),
                (48, 56, 62, 48, 77, 50),
                (88, 52, 96, 48, 105, 51),
                (105, 70),
                (-5, 70),
            ),
            rgba("#65D7C1", 72),
        )
        for x, y, e, c in ((9, 60, 0.8, "#8ACB9B"), (18, 54, 0.65, "#A4D6A0"),
                           (43, 62, 0.75, "#75C7A0"), (66, 55, 0.7, "#9BD5A5"),
                           (91, 62, 0.85, "#73C4A0")):
            corail(x, y, e, rgba(c, 155))
        tortue(55, 53, 0.72)
        for x, y, e, sens, c in ((14, 49, 0.45, 1, "#F4C66A"), (23, 52, 0.35, -1, "#F29C68"),
                                 (69, 47, 0.42, 1, "#F7D77E"), (82, 54, 0.38, -1, "#F29C68"),
                                 (38, 57, 0.32, 1, "#F7D77E")):
            poisson(x, y, e, sens, c)
        # Récif corallien au premier plan du lagon.
        for x, y, e, c in ((5, 70, 0.9, "#D68878"), (48, 68, 0.7, "#C77D83"),
                           (91, 69, 0.8, "#D68B72")):
            corail(x, y, e, rgba(c, 190))

    # 1.4 -- Va'a à balancier --------------------------------------------------

    def va_a():
        """Pirogue tongienne avec flotteur, mât et voile tressée."""
        # Reflet et sillage.
        ovale(27, 65, 20, 2.0, rgba("#063F59", 75))
        for x, y, l in ((7, 66, 12), (34, 67, 14), (14, 69, 9)):
            tracer(arc(x, y, x + l / 2, y - 0.8, x + l, y), rgba("#D8FFF1", 150), 0.38)

        # Flotteur et traverses de balancier.
        ligne(15, 60, 10, 66, bois_sombre, 0.8)
        ligne(36, 60, 42, 66, bois_sombre, 0.8)
        ligne(15, 59.5, 10, 65.5, bois_clair, 0.28)
        ligne(36, 59.5, 42, 65.5, bois_clair, 0.28)
        remplir(
            forme(
                (8, 65.5),
                (11, 64.5, 15, 64.7, 18, 65.5),
                (22, 66.5, 34, 66.5, 43, 65.2),
                (39, 68.0, 13, 68.2, 8, 65.5),
            ),
            degrade(0, 64, 0, 69, (0.0, bois_clair), (1.0, bois_sombre)),
        )
        ligne(10, 66.2, 41, 66.2, rgba("#F2C17B", 180), 0.35)

        # Mât et voile en pandanus.
        ligne(27, 59, 27, 36.5, bois_sombre, 0.85)
        ligne(27.3, 58.5, 27.3, 37, bois_clair, 0.25)
        voile = forme(
            (28, 39),
            (34, 40, 41, 48, 44, 55),
            (37, 54, 32, 56, 28, 56),
            (28, 39),
        )
        remplir(voile, degrade(28, 39, 44, 56, (0.0, "#FFF0BE"), (0.55, "#E5C384"), (1.0, "#B98B50")))
        painter.save()
        painter.setClipPath(voile, Qt.ClipOperation.IntersectClip)
        for i in range(-4, 12):
            x = 25 + i * 2.0
            ligne(x, 37, x + 20, 58, rgba("#9B7145", 95), 0.22)
            ligne(x + 20, 37, x, 58, rgba("#FFF4D0", 105), 0.20)
        painter.restore()
        tracer(voile, rgba("#6E4B31", 210), 0.35)
        ligne(28, 39, 28, 56, bois_sombre, 0.45)

        # Coque creusée dans un tronc, bord clair et intérieur sombre.
        coque = forme(
            (8, 57.5),
            (13, 60.5, 20, 62.5, 28, 62.5),
            (36, 62.5, 42, 60.0, 47, 56.8),
            (40, 59.0, 17, 59.0, 8, 57.5),
        )
        remplir(coque, degrade(0, 57, 0, 63, (0.0, "#C18A50"), (0.45, bois), (1.0, bois_sombre)))
        remplir(
            forme(
                (11, 57.7),
                (18, 59.0, 36, 59.0, 44, 57.2),
                (37, 58.7, 18, 58.7, 11, 57.7),
            ),
            "#3B2A25",
        )
        tracer(coque, rgba("#F0BE78", 220), 0.45)
        for x in (15, 21, 34, 40):
            ligne(x, 59.2, x + 0.5, 61.2, rgba("#3D2921", 170), 0.25)

        # Deux rameurs et leurs pagayes.
        for x, y, sens in ((19, 56.5, -1), (35, 56.3, 1)):
            disque(x, y - 3.0, 0.85, "#8E5538")
            ligne(x, y - 2.2, x, y + 0.4, "#8E5538", 1.25)
            ligne(x - 0.5, y - 0.8, x + sens * 2.0, y + 0.2, "#F2E0B5", 1.0)
            ligne(x + sens * 1.5, y - 1.8, x + sens * 4.0, y + 5.0, bois_sombre, 0.35)
            ovale(x + sens * 4.2, y + 5.4, 0.65, 1.25, bois_clair)

    # 1.5 -- Plage et fale -----------------------------------------------------

    def rivage():
        plage = forme(
            (-5, 76),
            (8, 70, 20, 66, 34, 71),
            (48, 77, 60, 76, 73, 69),
            (84, 64, 96, 65, 105, 69),
            (105, 105),
            (-5, 105),
        )
        remplir(
            plage,
            degrade(0, 65, 0, 103, (0.0, sable_clair), (0.42, sable), (1.0, "#C99A62")),
        )
        # Liseré humide et écume le long de la côte.
        cote = forme(
            (-5, 76),
            (8, 70, 20, 66, 34, 71),
            (48, 77, 60, 76, 73, 69),
            (84, 64, 96, 65, 105, 69),
            ferme=False,
        )
        tracer(cote, rgba("#8FC9B4", 190), 1.25)
        tracer(cote.translated(0, -1.0), rgba("#F4FFF1", 220), 0.55)
        for x, y, l in ((3, 73, 10), (26, 69, 9), (48, 75, 12), (82, 67, 10)):
            tracer(arc(x, y, x + l / 2, y - 1.5, x + l, y), rgba("#FFFFFF", 190), 0.45)

        # Grains de sable, empreintes et petits blocs de corail.
        alea = random.Random(2380)
        for _ in range(nombre(210 if detail else 65)):
            x, y = alea.uniform(0, 100), alea.uniform(73, 101)
            r = alea.uniform(0.08, 0.28)
            disque(x, y, r, rgba(alea.choice(("#FFF1C9", "#B88455", "#E7C28B")), 125))
        for x, y, e in ((7, 82, 0.65), (43, 79, 0.55), (91, 78, 0.65)):
            ovale(x, y, 2.2 * e, 1.0 * e, rgba("#8B6A52", 150))
            ovale(x - 0.4 * e, y - 0.25 * e, 1.5 * e, 0.55 * e, rgba("#D7B98C", 180))
        for x, y, e in ((48, 91, 0.7), (56, 96, 0.55), (96, 87, 0.6)):
            remplir(poly([(x - 1.5 * e, y), (x - 0.8 * e, y - 1.2 * e),
                          (x + 1.2 * e, y - 1.0 * e), (x + 1.8 * e, y + 0.4 * e)]),
                    rgba("#A58C72", 190))

    def sentier():
        """Dalles de corail qui guident le regard de la fale vers le premier plan."""
        for x, y, rx, ry in (
            (70, 77, 3.0, 1.15),
            (65, 82, 2.8, 1.10),
            (60, 87, 2.6, 1.00),
            (55, 92, 2.4, 0.95),
            (51, 97, 2.2, 0.85),
        ):
            ovale(x + 0.45, y + 0.55, rx * 1.05, ry * 0.85, rgba("#6B4936", 55))
            dalle = poly([
                (x - rx, y),
                (x - rx * 0.60, y - ry),
                (x + rx * 0.70, y - ry * 0.80),
                (x + rx, y + ry * 0.20),
                (x + rx * 0.30, y + ry),
                (x - rx * 0.80, y + ry * 0.60),
            ])
            remplir(
                dalle,
                degrade(0, y - ry, 0, y + ry, (0.0, "#E7D7B9"), (1.0, "#A58C72")),
            )
            tracer(dalle, rgba("#F4E7CD", 155), 0.25)
            if detail:
                ligne(x - rx * 0.45, y - ry * 0.25, x + rx * 0.35, y - ry * 0.40,
                      rgba("#FFF2D5", 125), 0.22)

    def fale():
        """Fale ouverte sur corail, toit de chaume et lueur de l'intérieur."""
        ovale(76, 73, 21, 3.0, rgba("#6B4936", 65))
        # Plateforme de corail en perspective.
        remplir(
            poly([(57, 69), (87, 67), (96, 73), (62, 76)]),
            degrade(0, 67, 0, 76, (0.0, "#E4D5B9"), (1.0, "#9C8973")),
        )
        for x, y, rx in ((61, 72, 2.0), (67, 73, 2.3), (74, 73, 2.1), (82, 72, 2.4), (90, 72, 2.0)):
            ovale(x, y, rx, 1.0, "#C7B89F")
            tracer(arc(x - rx, y, x, y - 1.0, x + rx, y), rgba("#F4E7CD", 170), 0.25)

        # Intérieur sombre et poteaux.
        remplir(poly([(61, 55), (88, 54), (91, 69), (59, 70)]), "#352A28")
        halo(76, 62, 11, 7, "#FFC46E", 145)
        for x in (62, 69, 77, 85, 90):
            ligne(x, 57, x - 0.5, 70, bois_clair, 0.85)
            ligne(x + 0.25, 57, x - 0.25, 70, rgba("#F2C17B", 170), 0.22)
        # Silhouettes discrètes sous le toit.
        for x, y in ((70, 66), (81, 65)):
            disque(x, y - 2.2, 0.75, "#6E4133")
            remplir(poly([(x - 0.8, y - 1.5), (x + 0.8, y - 1.5), (x + 1.2, y + 2.0), (x - 1.2, y + 2.0)]), "#6E4133")

        # Toit.arrondi en chaume, avec des rangs superposés.
        toit = forme(
            (56, 59),
            (59, 49, 67, 43, 76, 42),
            (85, 42, 93, 49, 97, 59),
            (87, 63, 66, 64, 56, 59),
        )
        remplir(
            toit,
            degrade(0, 42, 0, 64, (0.0, "#E2BC72"), (0.48, "#C79A55"), (1.0, "#8B6338")),
        )
        painter.save()
        painter.setClipPath(toit, Qt.ClipOperation.IntersectClip)
        for y in (46, 49, 52, 55, 58, 61):
            tracer(arc(55, y + 1.0, 76, y - 2.0, 98, y + 1.0), rgba("#6E4B2C", 155), 0.38)
            if detail:
                for i in range(36 if fin else 24):
                    x = 57 + i * (1.15 if fin else 1.7)
                    ligne(x, y - 1.4, x - 0.45, y + 0.5, rgba("#F5D88E", 125), 0.20)
        painter.restore()
        tracer(toit, rgba("#5B3D28", 220), 0.45)
        ligne(67, 43.2, 85, 43.2, bois_sombre, 0.75)
        # Petit croisillon de faîtage, sans masquer la silhouette du toit.
        ligne(73, 43, 71.5, 40.5, bois_sombre, 0.40)
        ligne(79, 43, 80.5, 40.5, bois_sombre, 0.40)
        ligne(71.5, 40.5, 80.5, 40.5, bois_clair, 0.30)

        # Poteaux avant et bord de plateforme.
        for x in (61, 69, 77, 85, 91):
            ligne(x, 59, x - 0.5, 71, bois_sombre, 0.9)
            ligne(x + 0.25, 59, x - 0.25, 71, bois_clair, 0.25)
        ligne(59, 70, 92, 68, rgba("#F0D39B", 190), 0.45)

    # 1.6 -- Cérémonie du kava -------------------------------------------------

    def coupe(x, y, e=1.0):
        """Coupe en coque de noix de coco utilisée pour servir le kava."""
        ovale(x, y + 1.0 * e, 2.0 * e, 0.65 * e, rgba("#4A2D24", 80))
        remplir(
            forme(
                (x - 1.8 * e, y - 0.8 * e),
                (x - 1.5 * e, y + 1.8 * e, x + 1.5 * e, y + 1.8 * e, x + 1.8 * e, y - 0.8 * e),
                (x + 1.0 * e, y + 0.2 * e, x - 1.0 * e, y + 0.2 * e, x - 1.8 * e, y - 0.8 * e),
            ),
            degrade(0, y - 1, 0, y + 2, (0.0, "#B47A45"), (1.0, "#4B3026")),
        )
        ovale(x, y - 0.8 * e, 1.8 * e, 0.55 * e, "#D09A5B")
        ovale(x, y - 0.65 * e, 1.35 * e, 0.35 * e, "#3B2B2A")

    def tanoa():
        """Tanoa sculpté, coupes et tapa géométrique au premier plan."""
        # Tapa posed en perspective, avec motifs tongiens discrets.
        tapa = poly([(3, 87), (38, 83), (49, 99), (0, 102)])
        remplir(tapa, degrade(0, 83, 0, 102, (0.0, "#F4E4BE"), (1.0, "#C9A979")))
        painter.save()
        painter.setClipPath(tapa, Qt.ClipOperation.IntersectClip)
        for i in range(-3, 10):
            x = i * 6
            ligne(x, 82, x + 18, 103, rgba("#9C6B4C", 85), 0.35)
            ligne(x + 18, 82, x, 103, rgba("#FFF4D5", 100), 0.28)
        for y in (88, 94, 100):
            ligne(0, y, 49, y - 4, rgba("#8B5B47", 120), 0.35)
        for x, y in ((8, 91), (18, 89), (30, 87), (40, 86), (12, 98), (27, 96), (42, 94)):
            remplir(poly([(x, y - 1.2), (x + 1.2, y), (x, y + 1.2), (x - 1.2, y)]), rgba("#9B4E45", 150))
        painter.restore()
        tracer(tapa, rgba("#8B6246", 170), 0.4)

        ovale(24, 94, 16, 3.0, rgba("#4A3028", 75))
        # Pied et corps du bol.
        remplir(
            poly([(20, 87), (28, 87), (30, 97), (18, 97)]),
            degrade(0, 87, 0, 97, (0.0, "#A66B3D"), (1.0, "#4A3026")),
        )
        ligne(19, 96, 30, 96, bois_clair, 0.55)
        bol = forme(
            (12, 78),
            (13, 84, 17, 89, 24, 90),
            (31, 89, 35, 84, 36, 78),
            (31, 81, 17, 81, 12, 78),
        )
        remplir(
            bol,
            degrade(0, 78, 0, 91, (0.0, "#C28A50"), (0.38, "#8C5535"), (1.0, "#3D2921")),
        )
        # Gravures et anneaux du tanoa.
        tracer(arc(13, 82, 24, 87, 35, 82), rgba("#E0AC68", 190), 0.45)
        tracer(arc(16, 85, 24, 89, 32, 85), rgba("#3D2921", 190), 0.4)
        if detail:
            for x in (17, 21, 25, 29, 33):
                remplir(poly([(x, 83), (x + 1.0, 84.2), (x, 85.4), (x - 1.0, 84.2)]), rgba("#E2B16C", 170))
        ovale(24, 78, 12, 3.0, "#D09A5B")
        ovale(24, 78.2, 10.2, 2.1, "#3B2B2A")
        halo(24, 77.5, 7, 1.4, "#8B6A58", 100)
        tracer(arc(12, 78, 24, 74.5, 36, 78), rgba("#F4C983", 220), 0.55)

        # Coupes réparties autour du bol, sans masquer sa silhouette.
        coupe(8, 88, 0.85)
        coupe(39, 88, 0.85)
        coupe(43, 94, 0.7)
        # Racines de kava et feuilles à côté du tapa.
        for dx, dy in ((-2, 1), (0, 2), (2, 1)):
            ligne(47, 91, 47 + dx, 91 + dy, "#80633D", 0.55)
        for dx, dy in ((-1.5, -1), (0, -2), (1.5, -1)):
            ovale(47 + dx, 89 + dy, 1.0, 0.45, "#4C8150")

    # 1.7 -- Cocotiers ---------------------------------------------------------

    def palmier(pied, controle, tete, envergure, sombre=False):
        """Cocotier annelé, palmes à folioles et noix de coco."""
        stipe = QPainterPath(QPointF(*pied))
        stipe.quadTo(QPointF(*controle), QPointF(*tete))
        tracer(stipe, "#2E2922" if sombre else bois_sombre, envergure * 0.14)
        tracer(stipe, "#725037" if sombre else "#B08450", envergure * 0.075)
        for i in range(1, 13 if detail else 6):
            p = stipe.pointAtPercent(i / (13 if detail else 6))
            ligne(
                p.x() - envergure * 0.065,
                p.y() + 0.18,
                p.x() + envergure * 0.065,
                p.y() - 0.18,
                "#3D2B22",
                0.24,
            )

        x, y = tete
        directions = (
            (-1.05, 0.30), (-0.95, -0.28), (-0.50, -0.68), (0.10, -0.80),
            (0.68, -0.58), (1.05, -0.08), (0.82, 0.48),
        )
        for i, (dx, dy) in enumerate(directions):
            palme = QPainterPath(QPointF(x, y))
            palme.quadTo(
                QPointF(x + dx * envergure * 0.5, y + dy * envergure * 0.5 - envergure * 0.38),
                QPointF(x + dx * envergure, y + dy * envergure),
            )
            couleur = ("#174C3D", "#2E7650", "#62A85B")[i % 3] if not sombre else ("#102F31", "#1C4540", "#315D48")[i % 3]
            for k in range(1, 11 if detail else 5):
                t = k / (11 if detail else 5)
                p = palme.pointAtPercent(t)
                a = math.radians(-palme.angleAtPercent(t))
                long = envergure * 0.27 * math.sin(math.pi * (0.12 + 0.85 * t))
                for cote in (-1, 1):
                    b = a + cote * 0.95
                    ligne(
                        p.x(), p.y(),
                        p.x() + long * math.cos(b),
                        p.y() + long * math.sin(b) + long * 0.30,
                        couleur,
                        0.48 if detail else 0.65,
                    )
            tracer(palme, "#8FAE55" if not sombre else "#49715A", 0.35)
        for dx, dy, c in ((-1.1, 1.0, "#9A7A35"), (0.9, 0.9, "#7D8A3A"), (-0.1, 1.7, "#86642F")):
            disque(x + dx * envergure / 18, y + dy * envergure / 18, envergure * 0.055, c)

    def cocotiers():
        palmier((-2, 101), (2, 72), (8, 43), 17, sombre=False)
        palmier((102, 102), (96, 70), (91, 38), 19, sombre=False)
        # Un deuxième cocotier plus discret derrière la fale.
        palmier((96, 69), (94, 54), (96, 43), 8, sombre=True)

    # 1.8 -- Flore et détails du premier plan ---------------------------------

    def hibiscus(x, y, e=1.0):
        for dx, dy in ((-1.0, 0), (0, -1.0), (1.0, 0), (0, 1.0)):
            ovale(x + dx * 1.25 * e, y + dy * 1.25 * e, 1.25 * e, 0.85 * e, "#E84F68")
        disque(x, y, 0.85 * e, "#F58A83")
        ligne(x, y, x + 2.3 * e, y - 1.8 * e, "#FFD66E", 0.35 * e)
        disque(x + 2.4 * e, y - 1.9 * e, 0.38 * e, "#FFE59A")

    def frangipani(x, y, e=1.0):
        for i in range(5):
            a = -math.pi / 2 + i * 2 * math.pi / 5
            ovale(x + math.cos(a) * 1.25 * e, y + math.sin(a) * 1.25 * e,
                  1.15 * e, 0.65 * e, "#FFF1C9")
        disque(x, y, 0.65 * e, "#F5C84E")

    def etoile_de_mer(x, y, e=1.0):
        points = []
        for i in range(10):
            r = 2.2 * e if i % 2 == 0 else 0.85 * e
            a = -math.pi / 2 + i * math.pi / 5
            points.append((x + r * math.cos(a), y + r * math.sin(a)))
        remplir(poly(points), "#D77C62")
        disque(x, y, 0.45 * e, "#F2B17E")

    def flore():
        # Feuilles et fleurs qui adoucissent les angles du décor.
        for x, y, e in ((48, 91, 0.75), (53, 96, 0.55), (91, 88, 0.8), (97, 94, 0.6)):
            ovale(x - 1.5 * e, y, 1.8 * e, 0.65 * e, "#3B7B4C")
            ovale(x + 1.5 * e, y - 0.5 * e, 1.8 * e, 0.65 * e, "#62A85B")
        hibiscus(48, 89, 0.85)
        hibiscus(94, 86, 0.75)
        frangipani(54, 94, 0.75)
        frangipani(88, 96, 0.65)
        etoile_de_mer(57, 86, 0.65)
        # Coquillage spiralé.
        ovale(66, 96, 2.0, 1.1, "#F4DFC0")
        for r in (1.5, 1.0, 0.5):
            tracer(arc(66 - r, 96, 66, 96 - r * 0.7, 66 + r, 96), rgba("#B98D73", 180), 0.25)

    # 1.9 -- Drapeau de Tonga --------------------------------------------------

    def drapeau():
        """Drapeau tongien aux proportions du PNG officiel fourni."""
        x0, y0, l, h = 5.0, 5.0, 25.0, 12.5
        rouge = "#C10000"
        painter.save()
        painter.translate(x0, y0)
        # Ombre portée discrète ; le drapeau lui-même reste rectangulaire.
        ombre = QPainterPath()
        ombre.addRect(QRectF(0.8, 1.0, l, h))
        remplir(ombre, rgba("#162D46", 65))
        cadre = QPainterPath()
        cadre.addRect(QRectF(0, 0, l, h))
        painter.setClipPath(cadre, Qt.ClipOperation.IntersectClip)
        painter.fillRect(QRectF(0, 0, l, h), QColor(rouge))

        # Le canton mesure 5/12 de la longueur et 1/2 de la hauteur.
        canton_l = l * 5 / 12
        canton_h = h / 2
        painter.fillRect(QRectF(0, 0, canton_l, canton_h), QColor("#FFFFFF"))

        # Croix coupée centrée : les proportions suivent le PNG de 2560 x 1280.
        cx, cy = canton_l / 2, canton_h / 2
        verticale = QRectF(
            cx - canton_l * 3 / 40,
            cy - canton_h * 3 / 8,
            canton_l * 3 / 20,
            canton_h * 3 / 4,
        )
        horizontale = QRectF(
            cx - canton_l * 9 / 40,
            cy - canton_h / 8,
            canton_l * 9 / 20,
            canton_h / 4,
        )
        painter.fillRect(verticale, QColor(rouge))
        painter.fillRect(horizontale, QColor(rouge))
        tracer(cadre, rgba("#FFFFFF", 190), 0.35)
        painter.restore()

    # 1.10 -- Composition générale --------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        ocean()
        ilots()
        lagon()
        va_a()
        rivage()
        sentier()
        fale()
        tanoa()
        cocotiers()
        flore()

        # Léger vignettage pour donner de la profondeur sans fermer le décor.
        bords = QRadialGradient(QPointF(50, 45), 76)
        bords.setColorAt(0.58, rgba("#102C3C", 0))
        bords.setColorAt(1.0, rgba("#102C3C", 45))
        painter.fillRect(QRectF(0, 0, 100, 100), QBrush(bords))
        if avec_drapeau:
            drapeau()
    finally:
        painter.restore()
