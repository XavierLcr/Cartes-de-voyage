################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.237 – Tokelau                                                            #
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


def draw_tokelau_icon(
    painter: QPainter,
    centre: QPointF,
    taille: float,
):
    """Vaka à balancier, tuluma et lagon d'un atoll au crépuscule."""

    bois = "#8A4F2D"
    bois_clair = "#C4834A"
    bois_sombre = "#4A2A1C"
    fibre = "#E8D29A"
    pandanus = "#E5C581"
    pandanus_ombre = "#B68C4E"
    sable = "#F3DFB6"
    sable_ombre = "#CFAE7C"
    vert = "#2F7650"
    vert_clair = "#55975A"
    vert_sombre = "#174637"
    jaune = "#FFD447"
    blanc = "#FFF8E8"
    nacre = "#DDF3F0"
    peau = "#9A5B3A"
    peau_ombre = "#784229"

    # Graine fixe : étoiles et grains de sable identiques à chaque dessin.
    alea = random.Random(237)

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

    def degrade_y(y1, y2, *couleurs):
        g = QLinearGradient(0, y1, 0, y2)
        for i, couleur in enumerate(couleurs):
            g.setColorAt(i / (len(couleurs) - 1), QColor(couleur))
        return g

    def degrade_x(x1, x2, *couleurs):
        g = QLinearGradient(x1, 0, x2, 0)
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
            painter.setPen(stylo(contour, epaisseur))
        painter.drawEllipse(QPointF(x, y), rx, ry)
        painter.setPen(Qt.PenStyle.NoPen)

    def lueur(x, y, rayon, couleur, opacite):
        g = QRadialGradient(QPointF(x, y), rayon)
        interieur, exterieur = QColor(couleur), QColor(couleur)
        interieur.setAlpha(opacite)
        exterieur.setAlpha(0)
        g.setColorAt(0.0, interieur)
        g.setColorAt(1.0, exterieur)
        painter.setBrush(g)
        painter.drawEllipse(QPointF(x, y), rayon, rayon)

    def etoile(x, y, rayon):
        """Étoile blanche à cinq branches, comme sur le drapeau."""
        points = []
        for i in range(10):
            r = rayon if i % 2 == 0 else rayon * 0.42
            a = math.radians(-90 + i * 36)
            points.append((x + r * math.cos(a), y + r * math.sin(a)))
        lueur(x, y, rayon * 2.4, "#FFF4C8", 85)
        remplir(poly(points), blanc)

    def nuage(x, y, e, couleur, reflet):
        for dx, dy, r in ((-4.5, 0.4, 2.2), (-1.4, -0.8, 3.1), (2.4, -0.1, 2.6)):
            disque(x + dx * e, y + dy * e, r * e, r * e * 0.62, couleur)
        disque(x, y + 1.1 * e, 8.0 * e, 1.3 * e, couleur)
        courbe(
            (x - 6 * e, y + 2 * e),
            (x, y + 2.8 * e),
            (x + 6 * e, y + 2 * e),
            reflet,
            0.45 * e,
        )

    def oiseau(x, y, e, couleur):
        courbe((x - 3 * e, y), (x - 1.4 * e, y - 1.8 * e), (x, y), couleur, 0.45 * e)
        courbe((x, y), (x + 1.4 * e, y - 1.8 * e), (x + 3 * e, y), couleur, 0.45 * e)

    def palmier(pied, controle, tete, envergure):
        """Cocotier : stipe annelé, palmes à folioles et noix."""
        stipe = QPainterPath(QPointF(*pied))
        stipe.quadTo(*controle, *tete)
        tracer(stipe, bois_sombre, envergure * 0.16)
        tracer(stipe, "#8C6842", envergure * 0.10)
        for i in range(1, 14):
            p = stipe.pointAtPercent(i / 14)
            trait(
                (p.x() - envergure * 0.07, p.y() + 0.15),
                (p.x() + envergure * 0.07, p.y() - 0.15),
                "#5C3D28",
                0.25,
            )

        x, y = tete
        for i, (dx, dy) in enumerate(
            (
                (-1.05, 0.30),
                (-0.95, -0.28),
                (-0.50, -0.68),
                (0.10, -0.80),
                (0.68, -0.58),
                (1.05, -0.08),
                (0.82, 0.48),
            )
        ):
            palme = QPainterPath(QPointF(x, y))
            palme.quadTo(
                x + dx * envergure * 0.5,
                y + dy * envergure * 0.5 - envergure * 0.38,
                x + dx * envergure,
                y + dy * envergure,
            )
            couleur = (vert_sombre, vert, vert_clair)[i % 3]
            # Folioles retombant de chaque côté de la nervure.
            for k in range(1, 12):
                t = k / 12
                p = palme.pointAtPercent(t)
                a = math.radians(-palme.angleAtPercent(t))
                long = envergure * 0.27 * math.sin(math.pi * (0.12 + 0.85 * t))
                for cote in (-1, 1):
                    b = a + cote * 0.95
                    trait(
                        (p.x(), p.y()),
                        (
                            p.x() + long * math.cos(b),
                            p.y() + long * math.sin(b) + long * 0.3,
                        ),
                        couleur,
                        0.55,
                    )
            tracer(palme, "#7E9B4E", 0.4)

        for dx, dy, c in (
            (-1.1, 1.0, "#9A7A35"),
            (0.9, 0.9, "#7D8A3A"),
            (-0.1, 1.7, "#86642F"),
        ):
            disque(x + dx, y + dy, 1.05, 1.15, c, contour=bois_sombre, epaisseur=0.2)

    def motu(x0, x1, y, hauteur):
        """Îlot corallien bas, couvert de végétation et de cocotiers."""
        remplir(forme((x0, y), ((x0 + x1) / 2, y - 1.4, x1, y)), "#E4C08E")
        x = x0 + 0.8
        while x < x1 - 0.8:
            h = hauteur * alea.uniform(0.55, 1.0)
            trait((x, y - 0.5), (x + 0.4, y - h), "#213F3C", 0.28)
            for dx, dy in (
                (-1.5, 0.5),
                (-1.0, -0.6),
                (0.4, -0.9),
                (1.5, -0.3),
                (1.4, 0.8),
            ):
                courbe(
                    (x + 0.4, y - h),
                    (x + 0.4 + dx * 0.6, y - h + dy - 0.7),
                    (x + 0.4 + dx, y - h + dy),
                    "#1D4A41",
                    0.42,
                )
            disque(x + 0.6, y - 0.9, 1.2, 0.85, "#24504A")
            x += alea.uniform(1.6, 2.8)

    def fale():
        """Maison ouverte au toit de pandanus, sur une plateforme de corail."""
        remplir(forme((68, 52.3), (93, 52.3), (95, 55.2), (66, 55.2)), "#C9BCA6")
        for x in range(68, 94, 3):
            disque(x, 54.0, 1.4, 0.8, "#E2D7C2", contour="#8F8271", epaisseur=0.18)
        # Intérieur ombré et poteaux de bois.
        remplir(
            poly([(70, 44.5), (91, 44.5), (91, 52.4), (70, 52.4)]),
            QColor(52, 30, 30, 190),
        )
        lueur(80.5, 49, 5.5, "#FFB347", 200)
        for x in (70.3, 75.2, 80.5, 85.8, 90.7):
            trait((x, 44.5), (x, 52.4), bois_clair, 0.8)
        # Toit arrondi en chaume, à rangs superposés.
        toit = forme(
            (65.5, 46.0),
            (69.0, 37.0, 74.5, 35.8),
            (80.5, 34.2, 86.5, 35.8),
            (92.0, 37.0, 95.5, 46.0),
            (80.5, 44.0, 65.5, 46.0),
        )
        remplir(toit, degrade_y(35, 46, "#D0A65F", "#8B6334"))
        painter.save()
        painter.setClipPath(toit, Qt.ClipOperation.IntersectClip)
        for y in (38.2, 40.8, 43.4, 46.0):
            courbe((64, y + 0.6), (80.5, y - 2.0), (97, y + 0.6), "#6E4B28", 0.35)
            for i in range(30):
                x = 65.5 + i * 1.05
                trait((x, y - 1.9), (x - 0.35, y - 0.2), "#F0CF88", 0.2)
        painter.restore()
        tracer(toit, "#5F3F22", 0.4)
        trait((74.5, 35.6), (86.5, 35.6), bois_sombre, 0.8)

    def panneau_solaire(x, y):
        """Panneau photovoltaïque incliné : les Tokelau misent sur le soleil."""
        trait((x + 1.4, y + 2), (x + 1.4, y + 5.2), "#C8D0D4", 0.5)
        trait((x + 5.2, y + 2), (x + 5.2, y + 5.2), "#C8D0D4", 0.5)
        panneau = poly(
            [(x + 1.2, y), (x + 7.4, y), (x + 6.0, y + 3.2), (x - 0.2, y + 3.2)]
        )
        remplir(panneau, degrade_y(y, y + 3.2, "#4E7FB5", "#173259"))
        tracer(panneau, "#E4EBEF", 0.35)
        for k in (1, 2):
            trait(
                (x + 1.2 + k * 2.07, y), (x - 0.2 + k * 2.07, y + 3.2), "#B9D0E4", 0.18
            )
        trait((x + 0.5, y + 1.6), (x + 6.7, y + 1.6), "#B9D0E4", 0.18)

    def voile():
        """Voile en pince de crabe, tressée en pandanus."""
        toile = forme(
            (32.0, 61.0),
            (27.5, 41.0, 34.5, 18.0),
            (38.5, 34.0, 60.5, 35.0),
            (50.0, 54.0, 32.0, 61.0),
        )
        remplir(toile, degrade_x(29, 60, "#FFE7A8", pandanus, pandanus_ombre))
        painter.save()
        painter.setClipPath(toile, Qt.ClipOperation.IntersectClip)
        # Tressage : deux familles de fibres croisées.
        for i in range(-30, 45):
            x = 25 + i * 1.7
            trait((x, 15), (x + 48, 63), QColor(140, 98, 48, 80), 0.2)
            trait((x + 48, 15), (x, 63), QColor(255, 244, 205, 110), 0.2)
        # Laizes cousues, rayonnant depuis le point d'amure.
        for bout in ((37, 23), (45, 32), (55, 35), (54, 45)):
            courbe(
                (32, 61),
                ((32 + bout[0]) / 2 - 2, (61 + bout[1]) / 2 - 2),
                bout,
                "#9C7440",
                0.45,
            )
        painter.restore()
        tracer(toile, bois_sombre, 0.45)
        # Vergues, mât et haubans de fibre de coco (kafa).
        courbe((32, 61), (27.5, 41), (34.5, 18), bois, 1.1)
        courbe((32, 61), (50, 54), (60.5, 35), bois, 1.1)
        trait((45.5, 65.0), (39.0, 26.0), bois_sombre, 1.25)
        trait((39.0, 26.0), (17.0, 61.5), "#D8C28E", 0.3)
        trait((39.0, 26.0), (70.0, 60.5), "#D8C28E", 0.3)
        for y in (26.4, 27.3, 28.2):
            trait((38.4, y), (40.2, y - 0.3), fibre, 0.4)
        # Flamme de fibres au sommet de la vergue.
        courbe((34.5, 18), (38.5, 16.4), (42.5, 18.4), "#E5634D", 0.8)
        courbe((34.5, 18.4), (37.5, 19.0), (40.0, 21.2), jaune, 0.6)

    def pecheur():
        """Pêcheur à la traîne, coiffé d'un chapeau tressé."""
        # Jambe repliée et pagne à motifs.
        courbe((60, 61), (55, 57.5), (52.5, 63.5), peau_ombre, 2.4)
        remplir(
            forme((57.0, 57.0), (64.5, 56.5), (65.5, 63.8), (59.0, 65.0, 54.5, 62.0)),
            "#285C91",
        )
        for x, y in ((58.0, 60.0), (60.8, 58.8), (63.3, 60.6), (60.5, 62.6)):
            disque(x, y, 0.55, 0.55, blanc)
        trait((57.3, 57.3), (64.2, 56.8), jaune, 0.9)
        # Torse, tête et cheveux.
        remplir(
            forme(
                (57.6, 57.2),
                (57.0, 50.0, 59.0, 47.8),
                (62.0, 46.6, 64.8, 48.4),
                (65.6, 52.0, 63.8, 56.8),
            ),
            peau,
        )
        disque(60.9, 44.4, 2.9, 3.2, peau)
        disque(59.2, 44.6, 1.5, 2.4, "#21191A")
        disque(62.2, 44.3, 0.35, 0.35, "#21191A")
        courbe((61.0, 46.2), (62.0, 46.8), (62.8, 46.2), peau_ombre, 0.35)
        # Chapeau à larges bords (pulou).
        remplir(
            forme((57.6, 42.6), (58.4, 38.2, 61.5, 38.6), (64.4, 39.0, 64.6, 42.6)),
            pandanus,
        )
        disque(61.0, 42.6, 5.3, 1.15, pandanus, contour=pandanus_ombre, epaisseur=0.35)
        trait((58.6, 41.2), (64.0, 41.2), "#B84A3A", 0.7)
        # Bras et canne en bambou.
        trait((60.0, 50.0), (63.5, 55.5), peau_ombre, 1.7)
        trait((63.5, 55.5), (67.5, 53.2), peau_ombre, 1.5)
        courbe((63.5, 56.5), (75, 45.0), (87.0, 45.5), "#D9B86A", 0.75)
        trait((63.8, 49.5), (66.0, 53.6), peau, 1.7)
        disque(67.4, 53.3, 1.0, 1.0, peau)
        # Ligne et leurre qui effleure le lagon.
        courbe((87.0, 45.5), (88.0, 58.0), (89.5, 68.5), "#F4F1E4", 0.22)
        for r in (2.2, 4.0):
            courbe(
                (89.5 - r, 68.8),
                (89.5, 68.8 + r * 0.45),
                (89.5 + r, 68.8),
                "#D5F2EA",
                0.3,
            )

    def vaka():
        """Pirogue à balancier en bois de kanava, à bordages ligaturés."""
        # Ombre et remous sur le lagon.
        disque(43, 72.3, 31, 2.4, QColor(8, 55, 80, 85))
        coque = forme(
            (13.0, 59.0),
            (18.0, 63.0, 30.0, 63.6),
            (55.0, 64.4, 66.0, 62.6),
            (71.0, 61.4, 74.0, 57.8),
            (73.0, 66.0, 65.0, 69.0),
            (43.0, 73.4, 23.0, 68.8),
            (16.0, 66.0, 13.0, 59.0),
        )
        remplir(coque, degrade_y(59, 72, bois_clair, bois, bois_sombre))
        painter.save()
        painter.setClipPath(coque, Qt.ClipOperation.IntersectClip)
        # Veinage du bois.
        for y in (65.2, 68.9, 70.4):
            courbe((13, y - 3), (43, y + 2.4), (74, y - 3.5), "#B56F3C", 0.22)
        # Joint du bordage, cousu en croix avec de la tresse de coco.
        joint = QPainterPath(QPointF(14, 61.5))
        joint.quadTo(43, 71.2, 73, 60.5)
        tracer(joint, bois_sombre, 0.55)
        for i in range(1, 22):
            p = joint.pointAtPercent(i / 22)
            trait((p.x() - 0.6, p.y() - 0.9), (p.x() + 0.6, p.y() + 0.9), fibre, 0.3)
            trait((p.x() + 0.6, p.y() - 0.9), (p.x() - 0.6, p.y() + 0.9), fibre, 0.3)
        painter.restore()
        tracer(coque, bois_sombre, 0.5)
        courbe((13, 59), (20, 63.6), (32, 63.8), "#E3A866", 0.7)
        courbe((32, 63.8), (58, 64.4), (74, 57.8), "#E3A866", 0.7)
        # Proue et poupe marquées d'incrustations de nacre.
        for x, y in ((18.0, 63.8), (21.0, 65.0), (65.5, 65.0), (68.5, 63.6)):
            remplir(
                poly([(x, y - 0.8), (x + 0.6, y), (x, y + 0.8), (x - 0.6, y)]), nacre
            )

        # Bras de liaison, fourches et balancier (ama).
        for x_haut, x_bas in ((31.0, 27.5), (53.0, 51.0)):
            courbe(
                (x_haut, 64.0), (x_bas + 0.5, 66.0), (x_bas, 74.2), bois_sombre, 1.35
            )
            courbe((x_haut, 64.0), (x_bas + 0.5, 66.0), (x_bas, 74.2), bois_clair, 0.7)
            trait((x_haut - 1.0, 63.2), (x_haut + 1.0, 65.0), fibre, 0.45)
            trait((x_haut + 1.0, 63.2), (x_haut - 1.0, 65.0), fibre, 0.45)
        ama = forme(
            (19.0, 73.4),
            (39.0, 72.2, 58.0, 73.4),
            (63.0, 73.8, 65.0, 72.6),
            (62.0, 76.8, 55.0, 76.6),
            (37.0, 77.4, 24.0, 76.4),
            (20.0, 75.8, 19.0, 73.4),
        )
        remplir(ama, degrade_y(72.5, 77, bois_clair, bois_sombre))
        tracer(ama, bois_sombre, 0.35)
        for x in (27.5, 51.0):
            for dx in (-0.8, 0.0, 0.8):
                trait((x + dx, 73.0), (x + dx, 75.0), fibre, 0.35)

        # Pagaie posée en travers.
        trait((19.0, 56.0), (35.0, 65.8), bois_clair, 0.9)
        painter.save()
        painter.translate(18.0, 55.4)
        painter.rotate(31.5)
        disque(0, 0, 3.8, 1.35, bois_clair, contour=bois_sombre, epaisseur=0.3)
        trait((-2.8, 0), (3.0, 0), bois, 0.3)
        painter.restore()

    def poisson(x, y, e, corps, nageoire, sens=1):
        painter.save()
        painter.translate(x, y)
        painter.scale(sens * e, e)
        remplir(poly([(-3.2, 0), (-5.8, -2.2), (-5.0, 0), (-5.8, 2.2)]), nageoire)
        remplir(forme((-1.8, -1.6), (0.2, -3.6, 2.0, -1.6)), nageoire)
        remplir(forme((-3.6, 0), (0, -3.5, 4.2, 0), (0, 3.5, -3.6, 0)), corps)
        for dx in (-1.4, 0.2):
            courbe((dx, -1.3), (dx + 0.8, 0), (dx, 1.3), nageoire, 0.35)
        disque(2.4, -0.4, 0.65, 0.65, blanc)
        disque(2.55, -0.4, 0.32, 0.32, "#13232B")
        painter.restore()

    def corail(x, y, hauteur, couleur):
        """Corail branchu dessiné par ramifications successives."""

        def branche(px, py, angle, longueur, niveau):
            a = math.radians(angle)
            qx, qy = px + longueur * math.cos(a), py + longueur * math.sin(a)
            trait((px, py), (qx, qy), couleur, 0.35 + niveau * 0.4)
            if niveau > 0:
                branche(qx, qy, angle - 30, longueur * 0.72, niveau - 1)
                branche(qx, qy, angle + 27, longueur * 0.76, niveau - 1)
            else:
                disque(qx, qy, 0.38, 0.38, "#FFE1C7")

        branche(x, y, -90, hauteur * 0.42, 3)

    def recif():
        """Coupe sous-marine : coraux, bénitier et poissons du lagon."""
        mer = forme(
            (0, 78.5),
            (12, 76.5, 25, 78.5),
            (38, 80.5, 50, 78.5),
            (62, 76.5, 75, 78.5),
            (88, 80.5, 100, 78.5),
            (100, 100),
            (0, 100),
        )
        remplir(mer, degrade_y(78, 100, "#1FA6AE", "#0E6783", "#08395B"))
        painter.save()
        painter.setClipPath(mer, Qt.ClipOperation.IntersectClip)
        # Rayons de lumière obliques.
        for x in (46, 60, 76, 91):
            remplir(
                poly([(x, 77), (x + 3.5, 77), (x - 5, 100), (x - 11, 100)]),
                QColor(190, 255, 235, 28),
            )
        remplir(
            forme(
                (36, 100),
                (48, 93.0, 60, 97.0),
                (72, 92.0, 84, 96.5),
                (93, 93.0, 101, 95.0),
                (101, 101),
            ),
            "#B9A477",
        )
        corail(52.0, 98.0, 11.0, "#F0776C")
        corail(95.0, 97.0, 13.0, "#E9A23B")
        corail(44.0, 100.0, 7.0, "#C56BC0")

        painter.translate(0, -2.2)
        # Corail-cerveau.
        disque(86.0, 98.0, 6.0, 4.2, "#8DAA5C", contour="#4F6B39", epaisseur=0.4)
        for r in (1.6, 3.1, 4.6):
            courbe((86 - r, 98), (86, 98 - r * 1.35), (86 + r, 98), "#D2E29A", 0.45)

        # Bénitier entrouvert, au manteau bleu.
        remplir(
            forme(
                (60.5, 96.0),
                (62.0, 101.5, 70.0, 101.0),
                (77.0, 101.0, 77.5, 96.0),
                (69.0, 99.0, 60.5, 96.0),
            ),
            "#C9C0AC",
        )
        levres = [
            (60.5, 96.0),
            (63, 93.4),
            (65.2, 95.6),
            (68, 93.0),
            (70.6, 95.6),
            (73.6, 93.2),
            (77.5, 96.0),
        ]
        remplir(forme(*levres, (69.0, 99.6, 60.5, 96.0)), "#2176C7")
        for x, y in ((64, 96.2), (67, 97.2), (70, 96.6), (73.5, 96.4)):
            disque(x, y, 0.55, 0.4, "#7FF0E6")
        for x in (65, 70, 74):
            courbe((x, 101), (x - 0.8, 99.4), (x - 0.4, 98.4), "#8E8572", 0.35)
        painter.restore()

        # Surface de l'eau et bulles.
        surface = QPainterPath(QPointF(0, 78.5))
        for c1, c2, x, y in (
            (12, 76.5, 25, 78.5),
            (38, 80.5, 50, 78.5),
            (62, 76.5, 75, 78.5),
            (88, 80.5, 100, 78.5),
        ):
            surface.quadTo(c1, c2, x, y)
        tracer(surface, "#D9FAF0", 0.65)
        poisson(56.0, 85.5, 1.05, "#20B59A", "#E4679C")  # poisson-perroquet
        poisson(78.0, 83.5, 0.75, jaune, "#E98A24", -1)
        poisson(86.0, 88.5, 0.6, jaune, "#E98A24", -1)
        poisson(72.0, 89.0, 0.55, "#F4F1E4", "#2A3D55", -1)
        for x, y, r in ((62.5, 83.0, 0.6), (63.6, 81.0, 0.4), (92, 84.5, 0.55)):
            disque(
                x, y, r, r, QColor(210, 250, 245, 60), contour="#CFF7EE", epaisseur=0.2
            )

    def plage():
        """Pointe de sable corallien au premier plan."""
        sol = forme((0, 73.5), (20, 74.0, 29, 82.0), (36, 89.0, 50, 100), (0, 100))
        remplir(sol, degrade_y(74, 100, sable, sable_ombre))
        painter.save()
        painter.setClipPath(sol, Qt.ClipOperation.IntersectClip)
        for _ in range(240):
            x, y = alea.uniform(0, 48), alea.uniform(73, 100)
            couleur = alea.choice(("#FFF4D8", "#B99767", "#E8A68C"))
            disque(x, y, 0.28, 0.22, couleur)
        painter.restore()
        ecume = QPainterPath(QPointF(0, 73.5))
        ecume.quadTo(20, 74.0, 29, 82.0)
        ecume.quadTo(36, 89.0, 50, 100)
        tracer(ecume, "#F5FFF8", 1.0)

    def natte():
        """Natte de pandanus tressée en damier, bordée de franges."""
        contour = poly([(3.0, 90.0), (31.0, 87.5), (38.0, 97.0), (6.0, 99.0)])
        disque(21, 96, 19, 4.5, QColor(90, 60, 30, 55))
        remplir(contour, pandanus)
        painter.save()
        painter.setClipPath(contour, Qt.ClipOperation.IntersectClip)
        for i in range(22):
            for j in range(8):
                if (i + j) % 2 == 0:
                    x, y = 1.0 + i * 1.8 + j * 0.5, 86.5 + j * 1.7
                    painter.fillRect(QRectF(x, y, 1.8, 1.7), QColor(pandanus_ombre))
        painter.restore()
        tracer(contour, "#8A6434", 0.55)
        for i in range(12):
            x = 7.0 + i * 2.7
            y = 99.0 - i * 0.17
            trait((x, y), (x - 0.4, y + 1.2), pandanus_ombre, 0.3)

    def tuluma():
        """Boîte de pêche étanche en bois sculpté, symbole national."""
        disque(17.0, 94.2, 12.5, 2.3, QColor(70, 40, 20, 100))
        corps = forme(
            (6.0, 80.5),
            (4.8, 87.0, 6.8, 92.6),
            (16.0, 97.0, 25.2, 92.6),
            (27.2, 87.0, 26.0, 80.5),
        )
        remplir(corps, degrade_x(5, 27, "#D08C4C", "#9B5730", "#4E2918"))
        painter.save()
        painter.setClipPath(corps, Qt.ClipOperation.IntersectClip)
        for x in (8.0, 11.5, 20.8, 23.8):
            courbe((x, 80), (x + (x - 16) * 0.12, 88), (x, 96), "#6E3A20", 0.28)
        courbe((5, 89.6), (16, 93.6), (27, 89.6), bois_sombre, 0.4)
        painter.restore()
        tracer(corps, bois_sombre, 0.55)

        # Couvercle ajusté, bombé, avec son rebord.
        disque(16.0, 80.4, 10.6, 3.2, "#6F3C22", contour=bois_sombre, epaisseur=0.5)
        disque(16.0, 79.3, 10.2, 2.9, "#B9743E", contour=bois_sombre, epaisseur=0.4)
        disque(16.0, 79.0, 7.4, 1.9, "#CC8A4E", contour="#8A4F2D", epaisseur=0.3)

        # Tenons percés et cordelette qui retient le couvercle.
        for x in (7.2, 24.8):
            disque(x, 83.2, 1.35, 1.7, bois, contour=bois_sombre, epaisseur=0.35)
            disque(x, 83.2, 0.45, 0.55, "#2B160D")
        for decalage in (0.0, 0.7):
            courbe(
                (7.2, 83.2),
                (6.8 + decalage, 79.0),
                (13.5, 77.6 + decalage),
                fibre,
                0.45,
            )
            courbe(
                (24.8, 83.2),
                (25.2 - decalage, 79.0),
                (18.5, 77.6 + decalage),
                fibre,
                0.45,
            )
        disque(16.0, 77.7, 2.8, 0.9, fibre, contour=pandanus_ombre, epaisseur=0.3)
        courbe((16.5, 77.8), (20.0, 74.8), (21.0, 77.0), fibre, 0.45)

        # Croix blanche de l'emblème national.
        remplir(
            poly(
                [
                    (14.9, 84.0),
                    (17.1, 84.0),
                    (17.1, 86.2),
                    (19.8, 86.2),
                    (19.8, 88.2),
                    (17.1, 88.2),
                    (17.1, 92.8),
                    (14.9, 92.8),
                    (14.9, 88.2),
                    (12.2, 88.2),
                    (12.2, 86.2),
                    (14.9, 86.2),
                ]
            ),
            blanc,
        )

    def leurre_en_nacre():
        """Leurre à bonite (pā) : lame de nacre, hameçon et touffe de fibres."""
        trait((27.5, 91.0), (31.0, 88.5), fibre, 0.3)
        lame = forme((30.5, 89.2), (36.0, 89.6, 39.0, 95.2), (33.0, 94.0, 30.5, 89.2))
        remplir(lame, degrade_x(30, 39, "#FFFFFF", "#BFE8E2", "#E4C7E8"))
        tracer(lame, "#6F8F90", 0.35)
        courbe((31.5, 90.0), (35.0, 91.6), (37.8, 94.4), "#FFFFFF", 0.35)
        hamecon = QPainterPath(QPointF(37.6, 94.2))
        hamecon.quadTo(37.2, 97.6, 34.6, 96.4)
        hamecon.quadTo(33.6, 95.6, 34.6, 94.8)
        tracer(hamecon, "#5B4632", 0.65)
        for dx, dy in ((2.6, 1.0), (2.2, 2.4), (1.2, 3.0)):
            trait((38.2, 94.8), (38.2 + dx, 94.8 + dy), "#F1E3C0", 0.3)
        disque(31.2, 89.6, 0.45, 0.45, bois_sombre)

    def coco_ouverte(x, y):
        disque(x, y + 0.4, 3.6, 2.7, "#6B4225", contour=bois_sombre, epaisseur=0.35)
        disque(x, y - 0.6, 3.3, 1.5, "#FFF9EB", contour="#8A5A32", epaisseur=0.45)
        disque(x, y - 0.5, 1.9, 0.8, "#CFE9E6")

    def encadrer(x, y, l, h, motif):
        """Drapeau dans un cartouche arrondi, comme sur les autres pays."""
        painter.save()
        painter.translate(x, y)
        fond = QPainterPath()
        fond.addRoundedRect(QRectF(0, 0, l, h), 1.3, 1.3)
        painter.strokePath(fond, QPen(QColor("#FFF1D6"), 1.5))
        painter.setClipPath(fond, Qt.ClipOperation.IntersectClip)
        motif(l, h)
        painter.restore()

    def bandeau(x, y, l, h, couleur):
        painter.fillRect(QRectF(x, y, l, h), QColor(couleur))

    def aplat(couleur, *points):
        p = QPainterPath(QPointF(*points[0]))
        for point in points[1:]:
            p.lineTo(*point)
        p.closeSubpath()
        painter.fillPath(p, QColor(couleur))

    def astre(x, y, r, couleur, n=5, creux=0.382, angle=-90):
        """Étoile à n branches."""
        points = []
        for i in range(2 * n):
            a, d = math.radians(angle + i * 180 / n), r * (creux if i % 2 else 1)
            points.append((x + d * math.cos(a), y + d * math.sin(a)))
        aplat(couleur, *points)

    def releve(couleur, contours, k):
        """Contours relevés sur le drapeau officiel, pour une hauteur de 100."""
        p = QPainterPath()
        p.setFillRule(Qt.FillRule.WindingFill)
        for contour in contours.split(" / "):
            points = [[float(v) * k for v in xy.split(",")] for xy in contour.split()]
            p.moveTo(*points[0])
            for point in points[1:]:
                p.lineTo(*point)
            p.closeSubpath()
        painter.fillPath(p, QColor(couleur))

    def union_jack(l, h, bleu="#012169", rouge="#C8102E"):
        """Drapeau britannique dans le rectangle (0, 0, l, h)."""

        def barre(x1, y1, x2, y2, couleur, epaisseur):
            p = QPainterPath(QPointF(x1, y1))
            p.lineTo(x2, y2)
            plat, droit = Qt.PenCapStyle.FlatCap, Qt.PenStyle.SolidLine
            painter.strokePath(p, QPen(QColor(couleur), epaisseur, droit, plat))

        painter.save()
        painter.setClipRect(QRectF(0, 0, l, h), Qt.ClipOperation.IntersectClip)
        painter.fillRect(QRectF(0, 0, l, h), QColor(bleu))
        for y1, y2 in ((0, h), (h, 0)):
            barre(0, y1, l, y2, "#FFFFFF", h * 0.2)
        triangles = QPainterPath()
        for a, b in (
            ((0, 0), (0, h / 2)),
            ((l / 2, 0), (l, 0)),
            ((l, h), (l, h / 2)),
            ((l / 2, h), (0, h)),
        ):
            triangles.moveTo(l / 2, h / 2)
            triangles.lineTo(*a)
            triangles.lineTo(*b)
            triangles.closeSubpath()
        painter.save()
        painter.setClipPath(triangles, Qt.ClipOperation.IntersectClip)
        for y1, y2 in ((0, h), (h, 0)):
            barre(0, y1, l, y2, rouge, h * 0.133)
        painter.restore()
        for couleur, e in (("#FFFFFF", h / 3), (rouge, h / 5)):
            barre(l / 2, 0, l / 2, h, couleur, e)
            barre(0, h / 2, l, h / 2, couleur, e)
        painter.restore()

    def tokelau(l, h):
        """Pirogue jaune et Croix du Sud."""
        pirogue = (
            "158.8,8.2 155.1,11.6 151.9,16.2 148.4,26.8 148.4,38.9 151.8,52.4 "
            "159.1,67.1 169,79.5 176.4,85.2 187.3,86.6 187.3,87.5 36.5,86.2 "
            "60.7,70.2 85.8,51.2 107.1,36.9 138.8,17.9 / 35.2,88.4 180.4,89.6 "
            "183.2,89.7 186.9,92 184.2,93.8 35.5,92.1 33.9,90.3"
        )
        bandeau(0, 0, l, h, "#012169")
        releve("#FFD100", pirogue, h / 100)
        for x, y, r in (
            (38.2, 12.6, 5.4),
            (15.0, 35.6, 5.4),
            (58.0, 29.6, 4.4),
            (38.2, 72.4, 6.2),
        ):
            astre(x * h / 100, y * h / 100, r * h / 100, "#FFFFFF")

    def nouvelle_zelande(l, h):
        """Drapeau néo-zélandais."""
        bandeau(0, 0, l, h, "#012169")
        union_jack(l / 2, h / 2)
        for x, y, r1, r2 in (
            (1.5, 0.2, 0.08, 0.053),
            (1.698, 0.372, 0.071, 0.044),
            (1.269, 0.4325, 0.08, 0.053),
            (1.5, 0.8, 0.088, 0.061),
        ):
            astre(x * h, y * h, r1 * h, "#FFFFFF")
            astre(x * h, y * h, r2 * h, "#C8102E")

    painter.save()

    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        # 1.1 -- Ciel du crépuscule et Croix du Sud ----------------------------
        painter.fillRect(
            QRectF(0, 0, 100, 43),
            degrade_y(0, 42, "#10234F", "#29467F", "#8B6A9E", "#F08F70", "#FFD48A"),
        )
        for _ in range(55):
            x, y = alea.uniform(1, 99), alea.uniform(1, 23)
            r = alea.uniform(0.1, 0.27)
            disque(x, y, r, r, QColor(255, 248, 225, alea.randint(80, 210)))

        # Gacrux (haut), Acrux (bas), Mimosa (gauche) et Delta (droite).
        etoile(57.6, 3.4, 1.8)
        etoile(58.4, 17.4, 2.1)
        etoile(52.6, 10.4, 1.8)
        etoile(62.6, 8.8, 1.5)

        # Soleil couchant sur le lagon.
        lueur(19, 41, 20, "#FFE08A", 210)
        disque(19, 40.5, 6.0, 6.0, "#FFE79B")

        nuage(12, 20, 0.9, "#685A8E", "#F5A07D")
        nuage(92, 9, 0.7, "#57548A", "#E9937F")
        nuage(7, 33, 0.65, "#B96F8B", "#FFD09A")
        nuage(63, 28, 0.8, "#C27A8D", "#FFD09A")
        oiseau(49, 23, 0.9, blanc)
        oiseau(56, 20, 0.65, blanc)
        oiseau(25, 30, 0.6, "#3D2F52")

        # 1.2 -- Lagon ---------------------------------------------------------
        painter.fillRect(
            QRectF(0, 41, 100, 59),
            degrade_y(41, 80, "#236D91", "#168C9E", "#2FB4AE", "#70D4BD"),
        )
        # Reflet du soleil en touches horizontales.
        for i in range(13):
            y = 43.0 + i * 2.3
            large = 5.5 - i * 0.22 + alea.uniform(-1, 1)
            x = 19 + alea.uniform(-1.8, 1.8)
            trait((x - large, y), (x + large, y), QColor(255, 214, 130, 175), 0.55)
        for _ in range(42):
            x, y = alea.uniform(0, 96), alea.uniform(46, 76)
            courbe(
                (x, y), (x + 2, y - 0.8), (x + 4, y), QColor(205, 248, 232, 120), 0.28
            )
        # Patates de corail vues par transparence.
        for x, y, rx in ((8, 67, 6), (80, 74, 9), (95, 60, 6), (70, 70, 4)):
            disque(x, y, rx, rx * 0.25, QColor(30, 75, 90, 75))

        # 1.3 -- Couronne de l'atoll à l'horizon -------------------------------
        # Îlots bas sur le récif, avec l'écume qui les relie.
        motu(-1.0, 11.0, 42.0, 5.5)
        motu(27.0, 39.0, 41.6, 4.0)
        for x0, x1 in ((11, 27), (39, 56)):
            trait((x0, 42.3), (x1, 42.3), "#EFFFF8", 0.35)

        # 1.4 -- Motu du village -----------------------------------------------
        remplir(
            forme(
                (55.0, 55.5),
                (64, 49.5, 80, 50.0),
                (94, 49.0, 101, 51.0),
                (101, 57.0),
                (80, 63.5, 55.0, 55.5),
            ),
            sable,
        )
        courbe((55.0, 55.8), (80, 64.2), (101, 57.3), "#E9FFF7", 0.65)
        palmier((68, 52), (62, 36), (65.5, 25.0), 9.5)
        palmier((92, 52), (97, 34), (89.0, 18.0), 12.0)
        palmier((96, 53), (100, 43), (97.0, 33.0), 7.5)
        fale()
        panneau_solaire(75.6, 54.0)
        panneau_solaire(83.6, 54.0)
        for x, y, r in ((67, 54.6, 2.0), (96, 53.5, 3.0), (99, 55, 2.6)):
            disque(x, y, r, r * 0.65, vert_sombre)
            disque(x - 0.5, y - 0.5, r * 0.65, r * 0.4, vert_clair)

        # 1.5 -- Coupe du récif et plage ---------------------------------------
        recif()
        plage()

        # 1.6 -- La vaka, sa voile et son pêcheur ------------------------------
        voile()
        pecheur()
        vaka()

        # 1.7 -- Premier plan : objets de pêche --------------------------------
        natte()
        tuluma()
        leurre_en_nacre()
        coco_ouverte(33.5, 84.0)

        # 1.8 -- Drapeaux de Tokelau et de la Nouvelle-Zélande -----------------
        encadrer(3, 3, 20.8, 10.4, tokelau)
        encadrer(26.4, 3, 20.8, 10.4, nouvelle_zelande)
    finally:
        painter.restore()
