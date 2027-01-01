################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.065 – Democratic Republic of the Congo                                   #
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


def draw_democratic_republic_of_the_congo_icon(
    painter: QPainter,
    centre: QPointF,
    taille: float,
):
    """Pêcheries Wagenia, volcan Nyiragongo et okapi.

    Géométrie commune :
    - horizon à y = 38, point de fuite de l'échafaudage en (44, 38) ;
    - un élément situé à la profondeur z est réduit d'un facteur 1 / z ;
    - soleil couchant à droite, donc faces droites éclairées ;
    - le courant va de gauche à droite : les nasses lui font face ;
    - reflets obtenus en redessinant les objets avec des hauteurs inversées.
    """

    HORIZON = 38.0
    FUITE_X = 44.0
    bois = "#7A4A2E"
    bois_clair = "#D08A52"
    bois_sombre = "#3C2219"
    liane = "#C9A45C"
    peau = "#633723"
    peau_claire = "#B26E45"
    robe = "#5A2A22"
    robe_sombre = "#381A18"
    robe_claire = "#9A4A32"
    creme = "#F4E7CF"
    noir = "#1B1416"

    # Graine fixe : vaguelettes, frondaisons et étoiles toujours identiques.
    alea = random.Random(65)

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

    def degrade(p1, p2, *couleurs):
        g = QLinearGradient(QPointF(*p1), QPointF(*p2))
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

    def disque(x, y, rx, ry, couleur, contour=None, epaisseur=0.2):
        painter.setBrush(QColor(couleur))
        if contour is None:
            painter.setPen(Qt.PenStyle.NoPen)
        else:
            painter.setPen(stylo(contour, epaisseur))
        painter.drawEllipse(QPointF(x, y), rx, ry)
        painter.setPen(Qt.PenStyle.NoPen)

    def lueur(x, y, rayon, couleur, opacite):
        g = QRadialGradient(QPointF(x, y), rayon)
        c0, c1 = QColor(couleur), QColor(couleur)
        c0.setAlpha(opacite)
        c1.setAlpha(0)
        g.setColorAt(0.0, c0)
        g.setColorAt(1.0, c1)
        painter.setBrush(g)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(QPointF(x, y), rayon, rayon)

    def feuille(x, y, longueur, largeur, angle, couleur, nervure="#8DB86A"):
        painter.save()
        painter.translate(x, y)
        painter.rotate(angle)
        remplir(
            forme(
                (0, 0),
                (longueur * 0.45, -largeur, longueur, 0),
                (longueur * 0.45, largeur, 0, 0),
            ),
            couleur,
        )
        trait((0, 0), (longueur * 0.9, 0), nervure, 0.25)
        for i in range(1, 5):
            px = longueur * i / 6
            for s in (-1, 1):
                trait(
                    (px, 0),
                    (
                        px + longueur * 0.1,
                        s * largeur * 0.3 * math.sin(math.pi * i / 6),
                    ),
                    nervure,
                    0.14,
                )
        painter.restore()

    # 1.1 -- Ciel, volcan et forêt lointaine -----------------------------------

    # Relief du volcan : graine distincte, calculé une fois (identique au reflet).
    relief = random.Random(3470)

    def briser(points, amplitude, niveaux=3):
        """Ligne brisée naturelle, par déplacements successifs des milieux."""
        for _ in range(niveaux):
            suite = [points[0]]
            for (x0, y0), (x1, y1) in zip(points, points[1:]):
                suite.append(
                    (
                        (x0 + x1) / 2 + relief.uniform(-amplitude, amplitude),
                        (y0 + y1) / 2 + relief.uniform(-amplitude, amplitude) * 0.6,
                    )
                )
                suite.append((x1, y1))
            points = suite
            amplitude *= 0.55
        return points

    # Profil concave, avec les épaulements de deux cratères latéraux.
    flanc_gauche = briser(
        [(5, 39.5), (15, 36.0), (21.5, 31.8), (25, 31.4), (31.5, 25.6), (38.4, 15.4)],
        0.75,
    )
    flanc_droit = briser(
        [
            (52.6, 15.0),
            (57.5, 22.4),
            (63.5, 29.2),
            (68.5, 29.8),
            (74, 34.6),
            (86, 39.5),
        ],
        0.75,
    )
    bord_avant = briser(
        [
            (38.4, 15.4),
            (40.8, 16.6),
            (43.0, 18.0),
            (45.8, 17.2),
            (48.6, 17.9),
            (50.6, 16.0),
            (52.6, 15.0),
        ],
        0.4,
        2,
    )
    bord_arriere = briser(
        [
            (38.4, 15.4),
            (40.2, 13.3),
            (42.4, 13.9),
            (44.6, 12.3),
            (47.2, 13.2),
            (49.8, 12.2),
            (52.6, 15.0),
        ],
        0.5,
        2,
    )

    # Arêtes descendant du cratère : (départ, coude, pied, largeur de l'ombre).
    aretes = []
    for depart, coude, pied, largeur in (
        ((39.2, 16.2), (31, 27.5), (16, 39.5), 3.6),
        ((41.0, 17.0), (36, 27.0), (27, 39.5), 4.4),
        ((44.6, 17.8), (42.5, 26.0), (38, 39.5), 3.8),
        ((47.4, 17.8), (49.5, 27.0), (50, 39.5), 4.8),
        ((50.4, 16.4), (55.5, 26.5), (63, 39.5), 4.0),
        ((52.2, 15.6), (60.0, 27.0), (75, 39.5), 3.0),
        ((22.5, 31.8), (19, 35.5), (10, 39.5), 2.2),
        ((67.5, 30.0), (70, 34.0), (71, 39.5), 2.6),
    ):
        crete = briser([depart, coude, pied], 1.0)
        branches = []
        for i in (5, 9, 12):
            x, y = crete[i]
            sens = relief.choice((-1, 1))
            branches.append(
                briser(
                    [
                        (x, y),
                        (
                            x + sens * relief.uniform(2.0, 4.5),
                            y + relief.uniform(3.5, 7.0),
                        ),
                    ],
                    0.6,
                    2,
                )
            )
        aretes.append((crete, branches, largeur))

    coulees = [
        (
            briser(
                [(43.0, 17.9), (42.0, 21.5), (43.4, 24.0), (40.6, 28.0), (39.6, 31.0)],
                0.55,
            ),
            1.0,
        ),
        (briser([(43.4, 24.0), (45.0, 26.8), (44.4, 29.6)], 0.45), 0.55),
        (briser([(48.6, 17.9), (50.2, 20.6), (49.6, 23.0), (52.4, 26.4)], 0.5), 0.75),
        (briser([(40.6, 28.0), (37.4, 29.8), (36.0, 32.6)], 0.4), 0.4),
    ]

    boisement = [
        (relief.uniform(5, 86), relief.uniform(32.5, 39.5), relief.uniform(0.35, 0.95))
        for _ in range(420)
    ]

    # Panache : (x, y, rayon, teinte), des volutes lointaines aux plus proches.
    volutes = []
    for x, y, r, c in (
        (12.0, 4.6, 2.6, "#3F416C"),
        (17.0, 3.2, 3.6, "#474572"),
        (23.0, 4.4, 4.0, "#52497A"),
        (29.5, 3.6, 4.6, "#604E7E"),
        (35.5, 6.0, 4.8, "#735481"),
        (41.5, 6.4, 4.4, "#8A5A7E"),
        (43.0, 9.4, 3.8, "#A9606F"),
        (45.6, 11.8, 3.0, "#D0705C"),
    ):
        for _ in range(7):
            a = relief.uniform(0, 2 * math.pi)
            d = relief.uniform(0.45, 0.95) * r
            volutes.append(
                (
                    x + d * math.cos(a),
                    y + d * math.sin(a) * 0.65,
                    r * relief.uniform(0.34, 0.55),
                    c,
                )
            )
        volutes.append((x, y, r, c))
        for _ in range(18):
            a = relief.uniform(0, 2 * math.pi)
            d = relief.uniform(0.8, 1.18) * r
            volutes.append(
                (
                    x + d * math.cos(a),
                    y + d * math.sin(a) * 0.72,
                    r * relief.uniform(0.13, 0.28),
                    c,
                )
            )

    braises = [(relief.uniform(-1, 1), relief.uniform(0.25, 1.0)) for _ in range(26)]

    def ligne(points, couleur, epaisseur):
        path = QPainterPath(QPointF(*points[0]))
        for p in points[1:]:
            path.lineTo(*p)
        tracer(path, couleur, epaisseur)

    def bouffee(x, y, r, couleur):
        """Volute en volume : clartés à droite (couchant), creux à gauche."""
        base = QColor(couleur)
        if r < 1.5:
            base.setAlpha(125)  # bords vaporeux
        g = QRadialGradient(QPointF(x, y), r, QPointF(x + r * 0.45, y + r * 0.1))
        g.setColorAt(0.0, base.lighter(155))
        g.setColorAt(0.55, base)
        g.setColorAt(1.0, base.darker(128))
        painter.setBrush(g)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(QPointF(x, y), r, r * 0.82)

    def volcan():
        """Nyiragongo : cratère béant, ravines, coulées et panache."""
        # Massifs voisins, pâlis par la distance.
        remplir(
            forme(
                (-1, 39.5),
                (-1, 33.5),
                (7, 30.2),
                (11, 28.8),
                (18, 29.4),
                (26, 33.0, 38, 39.5),
            ),
            "#6D4C78",
        )
        remplir(
            poly(
                [
                    (62, 39.5),
                    (70, 33.8),
                    (73.5, 34.6),
                    (80, 31.6),
                    (83, 33.0),
                    (87, 32.2),
                    (94, 35.4),
                    (101, 33.6),
                    (101, 39.5),
                ]
            ),
            "#96607E",
        )

        for x, y, r, c in volutes:
            bouffee(x, y, r, c)

        # Intérieur du cratère : paroi du fond éclairée par le lac de lave.
        cratere = poly(bord_arriere + bord_avant[::-1])
        remplir(cratere, degrade((0, 12.5), (0, 17.8), "#2B1A30", "#7A2A26", "#FF7A28"))
        painter.save()
        painter.setClipPath(cratere, Qt.ClipOperation.IntersectClip)
        for y, c in ((14.4, "#5A2830"), (15.7, "#B8452A")):
            courbe((39, y), (45.5, y - 0.9), (52, y - 0.2), c, 0.45)
        disque(45.6, 17.5, 5.6, 1.5, "#FF9A2E")
        disque(45.4, 17.4, 3.6, 0.9, "#FFE082")
        for x in (42.6, 44.8, 47.6):
            trait((x, 16.6), (x + 1.2, 17.6), "#8A2A1C", 0.2)
        painter.restore()
        ligne(bord_arriere, "#F08A55", 0.28)
        lueur(45.6, 15.4, 9.5, "#FF8A2C", 165)

        # Cône principal.
        cone = poly(flanc_gauche + bord_avant[1:-1] + flanc_droit)
        remplir(
            cone,
            degrade((14, 34), (68, 24), "#231F3C", "#3B2C50", "#6E405E", "#A85C62"),
        )
        painter.save()
        painter.setClipPath(cone, Qt.ClipOperation.IntersectClip)
        for crete, branches, largeur in aretes:
            n = len(crete) - 1
            gauche = [(x - largeur * i / n, y) for i, (x, y) in enumerate(crete)]
            droite = [(x + largeur * 0.62 * i / n, y) for i, (x, y) in enumerate(crete)]
            remplir(poly(crete + gauche[::-1]), QColor(16, 11, 32, 125))
            remplir(poly(crete + droite[::-1]), QColor(214, 112, 104, 70))
            ligne(crete, QColor(255, 160, 122, 140), 0.24)
            for branche in branches:
                ligne([(x - 0.45, y) for x, y in branche], QColor(14, 10, 30, 135), 0.6)
                ligne(branche, QColor(236, 138, 112, 95), 0.2)

        # Lueur du cratère sur les hautes pentes.
        lueur(45.6, 17.5, 10.0, "#FF6A30", 125)

        # Forêt d'altitude sur le piémont.
        for x, y, r in boisement:
            densite = 70 + int((y - 32.5) * 24)
            disque(x, y, r, r * 0.8, QColor(22, 34, 52, min(235, densite)))
            if r > 0.72:
                disque(
                    x + r * 0.4,
                    y - r * 0.35,
                    r * 0.3,
                    r * 0.25,
                    QColor(206, 110, 100, 120),
                )

        # Coulées : halo, lave rouge et cœur incandescent.
        for points, force in coulees:
            ligne(points, QColor(255, 92, 32, 55), 2.2 * force)
            ligne(points, "#E8481F", 0.72 * force)
            ligne(points[: len(points) * 2 // 3], "#FFB23E", 0.34 * force)
            x, y = points[-1]
            disque(x, y, 0.55 * force, 0.4 * force, "#FF7A28")
        painter.restore()

        # Lèvre du cratère, rougie par la lave, et arête droite au couchant.
        ligne(bord_avant, "#FFAA48", 0.4)
        ligne(flanc_droit, "#F39A72", 0.35)
        ligne(flanc_gauche, "#6A4A72", 0.25)

        # Projections incandescentes, en trajectoires paraboliques.
        for dx, force in braises[:16]:
            x = 45.6 + dx * 6.0
            y = 15.6 - force * 5.6 * (1 - 0.45 * abs(dx))
            courbe(
                (45.6 + dx * 1.6, 16.4),
                (45.6 + dx * 3.6, y - 1.8),
                (x, y),
                QColor(255, 156, 62, 115),
                0.11,
            )
            disque(x, y, 0.1 + 0.08 * force, 0.1 + 0.08 * force, "#FFD36A")

        # Nappes de brume accrochées aux pentes.
        for x, y, rx in ((20, 33.6, 13), (33, 35.0, 10), (63, 33.0, 12), (76, 35.8, 9)):
            disque(x, y, rx, 0.75, QColor(255, 184, 164, 60))
            disque(x + 3, y + 0.6, rx * 0.65, 0.55, QColor(255, 204, 180, 55))

    frondaisons = [
        (x * 2.3 + alea.uniform(-0.6, 0.6), alea.uniform(0.7, 1.25)) for x in range(45)
    ]

    def foret_lointaine():
        for base, couleur, amplitude, decalage in (
            (38.0, "#453A60", 3.6, 0.0),
            (39.3, "#2E3A4E", 2.4, 1.1),
        ):
            painter.fillRect(QRectF(0, base - 1.6, 100, 1.8), QColor(couleur))
            for x, e in frondaisons:
                h = amplitude * e * (0.75 + 0.25 * math.sin(x * 0.23 + decalage))
                disque(x + decalage, base - h * 0.55, 1.9 * e, h * 0.65, couleur)
                # Arête de lumière du couchant, sur la droite des cimes.
                courbe(
                    (x + decalage + 0.3, base - h * 1.15),
                    (x + decalage + 1.8 * e, base - h),
                    (x + decalage + 1.9 * e, base - h * 0.55),
                    QColor(255, 150, 110, 90),
                    0.25,
                )
        # Brume au ras du fleuve.
        painter.fillRect(
            QRectF(0, 35.5, 100, 3.5),
            degrade(
                (0, 35.5),
                (0, 39),
                QColor(255, 190, 160, 0).name(QColor.NameFormat.HexArgb),
                "#5CFFC3A8",
            ),
        )

    # 1.2 -- Pêcherie Wagenia --------------------------------------------------

    def point(z, dx=0.0, dy=0.0, hauteur=0.0, miroir=1):
        """Projette un point : décalage au sol (dx, dy), hauteur, profondeur z."""
        return (
            FUITE_X + (54.0 + dx) / z,
            HORIZON + (44.0 + dy - miroir * hauteur) / z,
        )

    def perche(a, b, z, miroir=1, epaisseur=1.7):
        """Rondin : âme sombre, corps brun et face éclairée à droite."""
        ep = epaisseur / z**0.85
        trait(a, b, bois_sombre, ep)
        trait(a, b, bois, ep * 0.68)
        trait((a[0] + ep * 0.2, a[1]), (b[0] + ep * 0.2, b[1]), bois_clair, ep * 0.22)

    def ligature(p, z):
        x, y = p
        r = 1.5 / z
        for i in (-0.5, 0.0, 0.5):
            trait(
                (x - r, y + (i - 0.35) * r),
                (x + r, y + (i + 0.35) * r),
                liane,
                0.38 / z**0.6,
            )
        courbe(
            (x + r * 0.5, y),
            (x + r * 1.5, y + r),
            (x + r * 0.9, y + r * 2.4),
            liane,
            0.25 / z**0.6,
        )

    def nasse(pointe, bouche, rayon, epaisseur):
        """Grande nasse conique en lianes tressées, ouverte face au courant."""
        px, py = pointe
        bx, by = bouche
        longueur = math.hypot(px - bx, py - by)
        ax, ay = (px - bx) / longueur, (py - by) / longueur
        nx, ny = -ay, ax

        def cercle(t, a):
            """Point du cerceau situé à la fraction t, entre bouche et pointe."""
            r = rayon * (1 - t)
            cx, cy = bx + (px - bx) * t, by + (py - by) * t
            return (
                cx + nx * r * math.cos(a) + ax * r * 0.42 * math.sin(a),
                cy + ny * r * math.cos(a) + ay * r * 0.42 * math.sin(a),
            )

        def arc(t, a0, a1, couleur, ep):
            path = QPainterPath(QPointF(*cercle(t, a0)))
            for i in range(1, 13):
                path.lineTo(*cercle(t, a0 + (a1 - a0) * i / 12))
            tracer(path, couleur, ep)

        # Fond sombre, puis nervures arrière, ombrées.
        remplir(
            poly([cercle(0, i * math.pi / 10) for i in range(20)]),
            QColor(36, 18, 16, 150),
        )
        for i in range(1, 8):
            trait(cercle(0, math.pi * i / 8), pointe, "#6E4A30", epaisseur * 0.7)
        for t in (0.2, 0.4, 0.6, 0.78):
            arc(t, 0, math.pi, "#6E4A30", epaisseur * 0.7)
        # Nervures avant, éclairées.
        for i in range(9):
            a = math.pi + math.pi * i / 8
            trait(cercle(0, a), pointe, "#E0B46C" if i > 3 else "#B98A50", epaisseur)
        for t in (0.2, 0.4, 0.6, 0.78):
            arc(t, math.pi, 2 * math.pi, "#F0CC84", epaisseur * 0.85)
        arc(0, 0, 2 * math.pi, bois_sombre, epaisseur * 2.4)
        arc(0, 0, 2 * math.pi, "#E7BC74", epaisseur * 1.2)

    profondeurs = (1.0, 1.4, 1.95, 2.7, 3.8, 5.5)
    postes_de_nasse = (1.14, 1.66, 2.32, 3.25)

    def echafaudage(miroir=1):
        """Perches calées dans la roche, liées par des lianes."""
        # Trépieds, du plus lointain au plus proche.
        for z in reversed(profondeurs):
            sommet = point(z, hauteur=34, miroir=miroir)
            for dx, dy in ((2.0, -3.5), (-8.0, 1.5), (7.0, 3.0)):
                pied = point(z, dx, dy, miroir=miroir)
                fin = (
                    sommet[0] - (pied[0] - sommet[0]) * 0.12,
                    sommet[1] - (pied[1] - sommet[1]) * 0.12,
                )
                perche(pied, fin, z, miroir)
            ligature(sommet, z)

        # Écume au pied des perches, sous les longerons et les nasses.
        if miroir == 1:
            for z in profondeurs:
                for dx, dy in ((-8.0, 1.5), (7.0, 3.0)):
                    x, y = point(z, dx, dy)
                    for j, r in enumerate((2.6, 4.4)):
                        courbe(
                            (x - r / z, y - 0.2 / z),
                            (x + 1.0 / z, y + (1.8 + j) / z),
                            (x + (r + 2.5) / z, y - 0.1 / z),
                            "#FFF0E6",
                            (0.8 - 0.3 * j) / z**0.6,
                        )

        # Longerons : ils convergent vers le point de fuite.
        z_min, z_max = profondeurs[0] * 0.88, profondeurs[-1]
        for hauteur, decalage, ep in (
            (27.0, 0.0, 1.8),
            (15.0, -2.0, 1.6),
            (14.2, 2.6, 1.6),
        ):
            etapes = [z_min] + [z for z in profondeurs] + [z_max * 1.04]
            for z1, z2 in zip(etapes, etapes[1:]):
                perche(
                    point(z1, decalage, 0, hauteur, miroir),
                    point(z2, decalage, 0, hauteur, miroir),
                    (z1 + z2) / 2,
                    miroir,
                    ep,
                )
            for z in profondeurs:
                ligature(point(z, decalage, 0, hauteur, miroir), z)

        # Nasses suspendues en amont.
        for z in reversed(postes_de_nasse):
            attache = point(z, 0, 0, 27, miroir)
            pointe = point(z, -1.0, 0, 16.5, miroir)
            bouche = point(z, -17.0, 3.0, 6.5, miroir)
            courbe(
                attache,
                ((attache[0] + pointe[0]) / 2 + 1.2 / z, (attache[1] + pointe[1]) / 2),
                pointe,
                liane,
                0.45 / z**0.6,
            )
            nasse(pointe, bouche, 6.6 / z, 0.42 / z**0.7)
            anneau = point(z, -10.0, 1.6, 11.5, miroir)
            trait(point(z, -4.0, 0, 27, miroir), anneau, liane, 0.3 / z**0.6)

    def pecheur(x, y, k, pose, miroir=1):
        """Pêcheur Wagenia en équilibre sur les rondins (hauteur 14 x k)."""
        painter.save()
        painter.translate(x, y)
        painter.scale(k, k * miroir)

        def membre(p0, p1, p2, couleur, ep):
            path = QPainterPath(QPointF(*p0))
            path.lineTo(*p1)
            path.lineTo(*p2)
            tracer(path, couleur, ep)

        if pose == "tire":
            membre((-0.6, -6.0), (-3.0, -3.2), (-2.2, 0), peau, 1.25)
            membre((0.8, -6.0), (2.6, -3.4), (2.8, 0), peau, 1.25)
            remplir(
                poly([(-1.8, -6.8), (1.8, -7.0), (1.6, -4.6), (-2.0, -4.4)]), "#2D6FA8"
            )
            remplir(
                forme(
                    (-1.6, -6.6), (-4.2, -9.0, -4.4, -11.2), (-1.6, -11.8, 1.6, -6.8)
                ),
                peau,
            )
            disque(-4.0, -12.6, 1.55, 1.7, peau)
            disque(-3.7, -13.3, 1.55, 1.1, noir)
            courbe((0.0, -10.0), (-2.5, -9.0), (-4.0, -10.8), peau_claire, 0.5)
            membre((-3.4, -10.2), (-5.8, -7.4), (-7.4, -5.0), peau, 0.95)
            membre((-2.4, -9.6), (-4.6, -6.4), (-6.6, -4.4), peau, 0.95)
            trait((-6.6, -4.4), (-8.4, 3.0), liane, 0.3)
        else:
            membre((-0.5, -6.2), (-1.5, -3.2), (-2.2, 0), peau, 1.25)
            membre((0.6, -6.2), (1.6, -3.2), (2.0, 0), peau, 1.25)
            remplir(
                poly([(-1.7, -7.2), (1.7, -7.2), (1.9, -4.8), (-1.9, -4.8)]), "#C8433F"
            )
            remplir(
                forme(
                    (-1.4, -7.0),
                    (-2.4, -11.4, -1.9, -12.0),
                    (1.9, -12.0),
                    (2.4, -11.4, 1.4, -7.0),
                ),
                peau,
            )
            courbe((1.8, -11.6), (2.3, -10.0), (1.4, -7.4), peau_claire, 0.45)
            disque(0, -13.9, 1.55, 1.75, peau)
            disque(-0.2, -14.6, 1.55, 1.1, noir)
            membre((-1.8, -11.4), (-3.6, -8.6), (-2.6, -6.6), peau, 0.95)
            # Prise du jour, brandie à bout de bras.
            membre((1.8, -11.4), (4.2, -12.6), (4.6, -15.6), peau, 0.95)
            remplir(
                forme((4.8, -15.4), (7.0, -14.0, 5.2, -10.8), (3.0, -13.4, 4.8, -15.4)),
                "#C9DCE0",
            )
            remplir(poly([(5.2, -11.0), (4.0, -9.4), (6.4, -9.6)]), "#8FAFB8")
            disque(5.0, -14.3, 0.28, 0.28, noir)
        painter.restore()

    def pecheurs(miroir=1):
        x, y = point(1.27, 0.5, 0, 15.6, miroir)
        pecheur(x, y, 1.18 / 1.27 * 1.05, "tire", miroir)
        x, y = point(2.05, -1.0, 0, 15.6, miroir)
        pecheur(x, y, 1.18 / 2.05 * 1.05, "brandit", miroir)

    def drapeau():
        """Drapeau : bleu ciel, diagonale rouge liserée de jaune et étoile."""
        x, y = point(1.4, hauteur=34)
        haut = y - 13.5
        trait((x, y + 1), (x, haut - 0.5), bois_clair, 0.6)
        tissu = forme(
            (x, haut),
            (x + 3.5, haut - 1.7, x + 7, haut),
            (x + 10.5, haut + 1.6, x + 13.5, haut + 0.2),
            (x + 13.5, haut + 8.4),
            (x + 10.5, haut + 9.8, x + 7, haut + 8.2),
            (x + 3.5, haut + 6.5, x, haut + 8.2),
        )
        remplir(tissu, "#007FFF")
        painter.save()
        painter.setClipPath(tissu, Qt.ClipOperation.IntersectClip)
        trait((x - 1, haut + 9.0), (x + 14.5, haut - 0.6), "#F7D618", 3.5)
        trait((x - 1, haut + 9.0), (x + 14.5, haut - 0.6), "#CE1021", 2.3)
        etoile = []
        for i in range(10):
            r = 1.8 if i % 2 == 0 else 0.72
            a = math.radians(-90 + 36 * i)
            etoile.append((x + 2.8 + r * math.cos(a), haut + 2.3 + r * math.sin(a)))
        remplir(poly(etoile), "#F7D618")
        painter.restore()

    def pirogue(x, y, e, miroir=1):
        painter.save()
        painter.translate(x, y)
        painter.scale(e, e * miroir)
        remplir(
            forme(
                (-16, -2.8),
                (-10, -0.8),
                (10, -0.8),
                (16, -3.2),
                (12, 1.6, 6, 1.6),
                (-8, 1.6),
                (-12, 1.4, -16, -2.8),
            ),
            bois_sombre,
        )
        courbe((-16, -2.8), (0, 0.6), (16, -3.2), bois_clair, 0.7)
        for px, couleur, h in ((-6.0, "#E3A12E", 9.5), (6.0, "#2F9C86", 7.0)):
            remplir(
                poly(
                    [
                        (px - 1.5, -0.8),
                        (px - 1.8, -h + 2),
                        (px + 1.8, -h + 2),
                        (px + 1.5, -0.8),
                    ]
                ),
                couleur,
            )
            disque(px, -h + 0.4, 1.5, 1.6, peau)
            trait((px - 3.4, -h + 1.0), (px + 4.4, 1.8), bois, 0.6)
            trait((px - 1.0, -h + 3.0), (px + 1.4, -h + 5.0), peau, 1.0)
        painter.restore()

    # 1.3 -- Okapi -------------------------------------------------------------

    def okapi():
        """Okapi, emblème de la forêt de l'Ituri, profil tourné vers la gauche.

        Dessiné tourné vers la droite dans son repère, puis retourné.
        """

        def patte(haut, milieu, sabot, largeurs, ombre=False, arriere=False):
            (x0, y0), (x1, y1), (x2, y2) = haut, milieu, sabot
            w0, w1, w2 = largeurs
            cuisse = poly([(x0 - w0, y0), (x0 + w0, y0), (x1 + w1, y1), (x1 - w1, y1)])
            canon = poly([(x1 - w1, y1), (x1 + w1, y1), (x2 + w2, y2), (x2 - w2, y2)])
            fond = "#3D1D1A" if ombre else robe
            clair = "#BFB29E" if ombre else creme
            remplir(cuisse, fond)
            disque(x1, y1, w1, w1, fond)
            painter.save()
            painter.setClipPath(cuisse, Qt.ClipOperation.IntersectClip)
            # Zébrures, légèrement obliques sur l'arrière-train.
            pente = 1.8 if arriere else 0.6
            for i in range(7):
                y = y0 + (y1 - y0) * (0.16 + i * 0.135)
                courbe(
                    (x0 - 9, y - pente),
                    (x1, y + 0.9),
                    (x0 + 9, y + pente * 0.4),
                    clair,
                    1.0 - i * 0.05,
                )
            painter.restore()
            remplir(canon, clair)
            # Bandes noires au jarret et au paturon.
            for t, ep in ((0.06, 1.5), (0.84, 1.1)):
                x, y = x1 + (x2 - x1) * t, y1 + (y2 - y1) * t
                trait((x - w1 * 0.75, y), (x + w1 * 0.75, y), noir, ep)
            trait((x1, y1 + 2), (x2, y2 - 3), QColor(70, 40, 34, 150), 0.5)
            remplir(
                poly(
                    [
                        (x2 - w2, y2 - 0.4),
                        (x2 + w2, y2 - 0.4),
                        (x2 + w2 + 0.9, y2 + 2.4),
                        (x2 - w2 - 0.3, y2 + 2.4),
                    ]
                ),
                noir,
            )

        # Membres éloignés, dans l'ombre.
        patte((-6, -25), (-5.0, -11), (-3.0, -0.5), (3.0, 1.45, 1.0), True, True)
        patte((10, -24), (13.0, -11), (15.0, -1.0), (2.6, 1.4, 0.95), True)
        # Queue.
        courbe((-15.5, -31), (-19.5, -27), (-18.0, -19), robe_sombre, 1.1)
        remplir(
            forme(
                (-18.0, -20), (-20.4, -16.5, -17.6, -13.8), (-16.2, -16.5, -18.0, -20)
            ),
            noir,
        )

        # Tronc : garrot plus haut que la croupe.
        tronc = QPainterPath(QPointF(-15.8, -27.0))
        tronc.cubicTo(-16.5, -35.0, -8.0, -36.0, -1.0, -36.0)
        tronc.cubicTo(3.0, -36.0, 6.0, -39.0, 9.0, -39.0)
        tronc.cubicTo(15.0, -35.0, 16.0, -27.0, 12.5, -21.0)
        tronc.cubicTo(8.0, -17.0, 0.0, -16.0, -8.0, -19.0)
        tronc.cubicTo(-13.0, -19.0, -15.4, -22.0, -15.8, -27.0)

        # Encolure et tête, tendues vers le feuillage.
        cou = forme(
            (3.0, -36.5),
            (10.0, -42.0, 15.0, -51.0),
            (21.0, -50.0),
            (19.0, -40.0, 14.0, -27.0),
            (7.0, -28.0, 3.0, -36.5),
        )
        remplir(cou, degrade((3, -30), (19, -50), robe, robe_claire))
        remplir(tronc, degrade((2, -38), (-4, -17), robe_claire, robe, robe_sombre))
        remplir(cou, degrade((4, -32), (20, -46), robe, robe_claire))
        # Reflet du couchant sur la croupe et le dos.
        courbe((-14.6, -31), (-11.0, -36.4), (-2.0, -35.4), "#E58B58", 0.9)
        courbe((-1.0, -35.6), (8.0, -41.0), (15.4, -51.2), "#C96F47", 0.55)
        courbe((5.0, -30), (9.0, -27), (11.0, -21.5), robe_sombre, 0.6)

        # Membres proches.
        patte(
            (-10.5, -28), (-13.5, -11.5), (-11.0, 0.0), (4.6, 1.65, 1.1), arriere=True
        )
        patte((7.0, -25), (8.2, -11.0), (8.0, 0.0), (3.4, 1.55, 1.05))

        # Oreille éloignée, puis tête allongée aux joues pâles.
        remplir(
            forme(
                (15.6, -52.0), (11.0, -60.0, 14.6, -61.6), (19.4, -58.0, 18.4, -52.4)
            ),
            robe_sombre,
        )
        tete = forme(
            (13.6, -49.0),
            (15.0, -55.5, 20.5, -54.0),
            (24.0, -51.5),
            (29.6, -45.6),
            (31.0, -42.6, 28.4, -41.4),
            (25.6, -40.4, 22.0, -43.6),
            (16.0, -43.0, 13.6, -49.0),
        )
        remplir(tete, degrade((14, -54), (30, -42), robe_claire, robe, robe_sombre))
        remplir(
            forme(
                (17.0, -49.6),
                (21.0, -51.6, 25.0, -48.0),
                (28.0, -44.6),
                (24.0, -43.0),
                (18.0, -44.2, 17.0, -49.6),
            ),
            "#D8C6AE",
        )
        remplir(
            forme(
                (26.0, -47.6),
                (30.8, -44.8, 30.4, -42.4),
                (28.4, -40.8, 25.8, -42.0),
                (24.8, -45.0, 26.0, -47.6),
            ),
            "#2A1D22",
        )
        courbe((25.4, -48.6), (27.6, -46.8), (29.4, -45.4), "#3A2226", 0.9)
        disque(29.2, -43.8, 0.55, 0.45, "#0A0708")
        courbe((25.4, -42.2), (27.4, -41.6), (29.4, -42.0), "#0A0708", 0.3)
        disque(21.0, -50.0, 1.25, 1.05, "#0D0809", contour="#C9A58A", epaisseur=0.25)
        disque(21.4, -50.4, 0.35, 0.35, "#FFF2DC")
        courbe((19.6, -51.4), (21.0, -52.4), (22.6, -51.2), robe_sombre, 0.45)
        # Ossicônes du mâle.
        for x0, x1, y1 in ((18.0, 19.4, -58.4), (20.0, 22.4, -57.2)):
            trait((x0, -53.4), (x1, y1), "#6A3A2A", 1.15)
            disque(x1, y1, 0.55, 0.55, noir)
        # Grande oreille proche, très mobile.
        remplir(
            forme((13.4, -50.6), (4.6, -56.0, 6.6, -59.6), (13.4, -60.4, 16.6, -53.0)),
            robe,
        )
        remplir(
            forme((13.0, -52.0), (7.6, -55.4, 8.0, -57.8), (12.4, -57.8, 15.0, -53.4)),
            "#C98F76",
        )
        for dx in (0.0, 1.4, 2.8):
            trait((10.0 + dx, -56.0), (12.4 + dx * 0.7, -53.6), "#F3DDC0", 0.22)
        # Longue langue préhensile, bleu nuit.
        courbe((28.4, -41.6), (33.6, -39.0), (33.6, -45.0), "#3E4470", 1.25)
        courbe((28.8, -42.0), (33.0, -40.0), (33.2, -44.2), "#7880B0", 0.35)

    # 1.4 -- Eau ---------------------------------------------------------------

    rides = [
        (
            alea.uniform(-4, 100),
            HORIZON + 1.5 + 61 * alea.random() ** 1.35,
            alea.uniform(0.6, 1.3),
        )
        for _ in range(260)
    ]

    painter.save()

    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        # 1.4.1 -- Ciel du soir ------------------------------------------------
        painter.fillRect(
            QRectF(0, 0, 100, HORIZON + 1),
            degrade(
                (0, 0),
                (0, HORIZON),
                "#20264F",
                "#584078",
                "#C45C6A",
                "#F9925A",
                "#FFD083",
            ),
        )
        for _ in range(35):
            x, y = alea.uniform(0, 100), alea.uniform(0, 14)
            r = alea.uniform(0.1, 0.24)
            disque(x, y, r, r, QColor(255, 244, 220, alea.randint(80, 190)))
        lueur(87, 27, 24, "#FFC45E", 235)
        disque(87, 27, 5.0, 5.0, "#FFE9A6")
        for x, y, long, c in (
            (66, 14, 26, "#8D4F78"),
            (70, 19.5, 24, "#D16B68"),
            (1, 24, 20, "#A95674"),
            (58, 29, 15, "#E98061"),
        ):
            remplir(
                forme(
                    (x, y),
                    (x + long * 0.3, y - 2.0, x + long * 0.55, y - 0.6),
                    (x + long * 0.75, y - 1.6, x + long, y),
                    (x + long * 0.5, y + 1.0, x, y),
                ),
                c,
            )
            courbe(
                (x + 2, y + 0.3),
                (x + long * 0.5, y + 1.1),
                (x + long - 2, y + 0.3),
                "#FFC078",
                0.35,
            )
        volcan()
        for x, y, e in ((62, 9, 1.0), (68, 12, 0.7), (57, 13, 0.5)):
            courbe((x - 2.4 * e, y), (x - e, y - 1.5 * e), (x, y), "#2A1E38", 0.45 * e)
            courbe((x, y), (x + e, y - 1.5 * e), (x + 2.4 * e, y), "#2A1E38", 0.45 * e)
        foret_lointaine()

        # 1.4.2 -- Fleuve et reflets du ciel -----------------------------------
        eau = QRectF(0, HORIZON + 0.6, 100, 100 - HORIZON)
        painter.fillRect(
            eau,
            degrade((0, HORIZON), (0, 100), "#F2A36E", "#A8627A", "#3D426B", "#16233F"),
        )
        painter.save()
        painter.setClipRect(eau, Qt.ClipOperation.IntersectClip)
        painter.save()
        painter.setOpacity(0.45)
        painter.translate(0, 2 * HORIZON + 0.6)
        painter.scale(1, -1)
        volcan()
        foret_lointaine()
        lueur(87, 27, 14, "#FFC45E", 235)
        disque(87, 27, 5.0, 5.0, "#FFE9A6")
        painter.restore()
        # Traînées du soleil et de la lave sur l'eau.
        for x_axe, couleur, n in ((87, "#FFE08C", 22), (45, "#FF8A3C", 15)):
            for i in range(n):
                y = HORIZON + 1.4 + i * (1.2 + i * 0.07)
                demi = (1.2 + i * 0.27) * alea.uniform(0.5, 1.2)
                x = x_axe + alea.uniform(-1.6, 1.6)
                c = QColor(couleur)
                c.setAlpha(max(60, 215 - i * 8))
                trait((x - demi, y), (x + demi, y), c, 0.2 + i * 0.025)

        # Reflets des objets, avant les rides qui les fragmentent.
        painter.save()
        painter.setOpacity(0.36)
        pirogue(31.0, 46.5, 0.4, -1)
        echafaudage(-1)
        pecheurs(-1)
        painter.restore()
        painter.restore()

        # 1.4.3 -- Rides, courant et pirogue -----------------------------------
        for i, (x, y, f) in enumerate(rides):
            k = (y - HORIZON) / 62
            couleur = QColor(255, 186, 150, 105) if i % 3 else QColor(14, 24, 55, 125)
            trait((x, y), (x + (1.0 + 6.5 * k) * f, y), couleur, 0.14 + 0.45 * k)
        pirogue(31.0, 46.5, 0.4)
        trait((23, 47.6), (39, 47.6), QColor(255, 225, 205, 170), 0.3)

        # Rapides : l'écume file vers l'aval, à droite.
        for x, y, e in (
            (57, 43.0, 0.3),
            (72, 45.0, 0.45),
            (88, 48.5, 0.6),
            (96, 57.0, 0.95),
            (62, 70.0, 1.1),
            (84, 93.0, 1.8),
            (60, 88.0, 1.3),
        ):
            remplir(
                forme(
                    (x - 4 * e, y),
                    (x - 2 * e, y - 3.0 * e, x + e, y - 2.2 * e),
                    (x + 3.5 * e, y - 1.6 * e, x + 4 * e, y),
                ),
                "#2C2130",
            )
            courbe(
                (x - 0.5 * e, y - 2.4 * e),
                (x + 2.6 * e, y - 2.0 * e),
                (x + 3.8 * e, y - 0.2 * e),
                "#D77A62",
                0.35 * e,
            )
            for j in range(4):
                courbe(
                    (x - 4.5 * e + j * e, y + j * 0.55 * e),
                    (x + 2 * e + j * 2 * e, y - 1.2 * e + j * 0.7 * e),
                    (x + 7 * e + j * 2.4 * e, y + 0.3 * e + j * 0.6 * e),
                    QColor(255, 232, 224, 215 - j * 40),
                    (0.9 - j * 0.14) * e**0.6,
                )

        # 1.4.4 -- Pêcherie Wagenia --------------------------------------------
        # Socles rocheux percés, où se calent les perches.
        for z in reversed(profondeurs):
            for dx, dy in ((2.0, -3.5), (-8.0, 1.5), (7.0, 3.0)):
                x, y = point(z, dx, dy)
                disque(x, y + 0.5 / z, 4.0 / z, 1.6 / z, "#2B2030")
                disque(x + 0.5 / z, y + 0.1 / z, 2.9 / z, 0.9 / z, "#7D5060")
                disque(x, y, 1.1 / z, 0.55 / z, "#17101A")
        echafaudage()
        # Bouillonnement sous les bouches de nasse.
        for z in postes_de_nasse:
            x, y = point(z, -17.0, 4.0)
            for dx, dy, r in (
                (-4.5, 1.2, 1.3),
                (-1.0, 2.0, 2.0),
                (3.0, 1.4, 1.5),
                (6.5, 0.8, 0.9),
            ):
                disque(x + dx / z, y + dy / z, r / z, r * 0.45 / z, "#FBE6E0")
        pecheurs()
        drapeau()

        # 1.4.5 -- Berge et feuillage de la forêt de l'Ituri -------------------
        for x, y, r, c in (
            (-3, 30, 8.0, "#122C2B"),
            (2, 37, 6.0, "#173832"),
            (-2, 50, 7.0, "#122C2B"),
            (-1, 63, 8.5, "#173832"),
            (-3, 77, 8.0, "#122C2B"),
        ):
            disque(x, y, r, r * 0.9, c)
        for _ in range(95):
            y = alea.uniform(24, 84)
            x = alea.uniform(-4, 3.5)
            feuille(
                x,
                y,
                alea.uniform(3.0, 5.5),
                alea.uniform(1.0, 1.7),
                alea.uniform(-70, 70),
                alea.choice(("#16362F", "#1F4A3A", "#285C42")),
                "#3F7552",
            )
        courbe((-2, 74), (6.0, 57), (2.0, 27), "#3A2420", 1.5)
        for x, y, long, large, angle, couleur in (
            (2.0, 27, 11, 3.4, -35, "#2E6B4A"),
            (3.2, 34, 9, 3.0, 25, "#3C7F50"),
            (3.6, 41, 8, 2.8, -18, "#4A9056"),
            (4.0, 48, 10, 3.2, 38, "#2E6B4A"),
            (3.4, 56, 9, 3.0, -30, "#3C7F50"),
            (2.0, 66, 11, 3.6, 12, "#2E6B4A"),
            (1.0, 30, 9, 2.8, -105, "#245540"),
        ):
            feuille(x, y, long, large, angle, couleur)

        # 1.4.6 -- Okapi dans l'eau calme et son reflet ------------------------
        ligne_eau = 87.0

        def placer_okapi():
            painter.translate(33.0, ligne_eau + 0.8)
            painter.scale(-0.93, 0.93)
            okapi()

        # Anse calme : l'eau lisse y renvoie une image nette.
        disque(27, 93.0, 31, 9.0, QColor(18, 30, 58, 120))
        painter.save()
        painter.setClipRect(
            QRectF(0, ligne_eau, 66, 100 - ligne_eau), Qt.ClipOperation.IntersectClip
        )
        painter.setOpacity(0.48)
        painter.translate(0, 2 * ligne_eau)
        painter.scale(1, -1)
        placer_okapi()
        painter.restore()

        painter.save()
        painter.setClipRect(
            QRectF(0, 0, 100, ligne_eau), Qt.ClipOperation.IntersectClip
        )
        placer_okapi()
        painter.restore()

        # La feuille que la langue vient saisir.
        courbe((-1, 41.0), (0.5, 43.5), (1.9, 46.0), "#4A6B3A", 0.5)
        feuille(1.9, 46.0, 6.0, 2.0, -122, "#5A9C55", "#B5D98A")
        feuille(1.9, 46.0, 5.0, 1.7, 168, "#4A8C50", "#B5D98A")

        # Ronds dans l'eau autour de chaque patte, puis rides sur le reflet.
        for x in (43.2, 35.8, 25.5, 19.1):
            for r, a in ((2.2, 210), (4.0, 120)):
                painter.setBrush(Qt.BrushStyle.NoBrush)
                painter.setPen(stylo(QColor(255, 205, 180, a), 0.28))
                painter.drawEllipse(QPointF(x, ligne_eau), r, r * 0.26)
                painter.setPen(Qt.PenStyle.NoPen)
        for i in range(17):
            x = alea.uniform(6, 50)
            y = ligne_eau + 1.6 + i * 0.68
            trait((x, y), (x + alea.uniform(3, 8), y), QColor(120, 100, 150, 140), 0.28)

        # 1.4.7 -- Premier plan ------------------------------------------------
        for x, y, long, large, angle, couleur in (
            (-3, 101, 24, 5.6, -68, "#1E4A38"),
            (-2, 98, 19, 4.8, -35, "#2D6846"),
            (-2, 101, 18, 4.2, -8, "#1E4A38"),
            (-3, 92, 13, 3.6, -52, "#3C7F50"),
        ):
            feuille(x, y, long, large, angle, couleur)

    finally:
        painter.restore()
