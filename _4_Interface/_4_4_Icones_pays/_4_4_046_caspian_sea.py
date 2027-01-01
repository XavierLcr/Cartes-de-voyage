################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.046 – Mer Caspienne                                                      #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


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


def draw_caspian_sea_icon(
    painter: QPainter,
    centre: QPointF,
    taille: float,
):
    """Vue mi-air, mi-eau : phoques, bélugas et falaises.

    Au-dessus : falaises calcaires du Manguistaou, flamants et plateformes
    pétrolières sur pilotis. En dessous : esturgeons, phoques et bancs de kilkas.
    Le soleil est en haut à droite.
    """

    HORIZON = 37.0
    blanc = "#FFF9EC"
    sombre = "#1E2C33"

    # Graine fixe : galets, taches et vaguelettes identiques à chaque dessin.
    alea = random.Random(46)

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

    # 1.1 -- Ciel et rivage lointain -------------------------------------------

    def nuage(x, y, e):
        for dx, dy, r in ((-4.6, 0.3, 2.3), (-1.3, -1.2, 3.4), (2.7, -0.3, 2.8)):
            disque(x + dx * e, y + dy * e, r * e, r * e * 0.65, "#E3EEF2")
            disque(
                x + (dx + 0.5) * e,
                y + (dy - 0.4) * e,
                r * e * 0.82,
                r * e * 0.52,
                "#FFFDF4",
            )
        disque(x, y + 1.5 * e, 8.0 * e, 0.95 * e, "#CFDFE8")

    def sterne(x, y, e, sens=1):
        """Sterne caspienne : grand bec rouge et calotte noire."""
        painter.save()
        painter.translate(x, y)
        painter.scale(e * sens, e)
        remplir(
            forme((0.5, -0.4), (-2.5, -6.5, -8.5, -7.4), (-4.0, -3.5, -2.5, 0.2)),
            "#AFC0CB",
        )
        remplir(
            forme((0.8, -0.2), (2.0, -6.0, 7.0, -8.6), (4.6, -3.6, 3.2, 0.2)), "#D5E0E6"
        )
        trait((-8.5, -7.4), (-6.2, -6.2), "#3C4A55", 0.8)
        trait((7.0, -8.6), (5.4, -6.6), "#3C4A55", 0.8)
        remplir(
            forme((-4.8, 0.2), (-0.5, -1.9, 4.4, -0.6), (1.0, 2.2, -4.8, 0.2)), blanc
        )
        remplir(poly([(-4.0, 0.0), (-7.8, -0.6), (-6.2, 0.4), (-7.6, 1.5)]), blanc)
        disque(4.2, -0.5, 1.5, 1.2, blanc)
        remplir(forme((3.0, -1.2), (4.4, -2.4, 5.7, -0.8), (4.3, -0.8)), "#17191D")
        remplir(poly([(5.4, -0.8), (8.8, 0.5), (5.2, 0.3)]), "#E4462F")
        disque(4.9, -0.6, 0.28, 0.28, "#17191D")
        painter.restore()

    def falaises(miroir=1):
        """Plateau de calcaire blanc et ocre, raviné par l'érosion."""

        def m(y):
            return y if miroir == 1 else 2 * 52.0 - y

        massif = poly(
            [
                (x, m(y))
                for x, y in (
                    (-1, 17),
                    (6, 15.5),
                    (9, 18),
                    (15, 16.5),
                    (20, 17.5),
                    (21.5, 23),
                    (25, 25),
                    (26, 31),
                    (31, 36),
                    (33, 43),
                    (38, 52),
                    (-1, 52),
                )
            ]
        )
        remplir(
            massif,
            degrade((0, m(16)), (0, m(52)), "#FBF0D6", "#EBCB99", "#D89F78", "#E8CFA2"),
        )
        painter.save()
        painter.setClipPath(massif, Qt.ClipOperation.IntersectClip)
        # Strates sédimentaires, légèrement inclinées.
        for y, couleur, ep in (
            (21, "#E3B98A", 1.3),
            (25, "#FFF8E6", 1.0),
            (29.5, "#C9846A", 1.6),
            (33, "#F6E2BC", 1.1),
            (38, "#D49A6E", 1.8),
            (43, "#FFF3D8", 1.4),
            (47.5, "#B98468", 1.0),
        ):
            courbe((-1, m(y + 0.8)), (16, m(y - 1.4)), (40, m(y + 0.6)), couleur, ep)
        # Ravines irrégulières : creux dans l'ombre, arête éclairée à droite.
        for x, haut, bas, large in (
            (4.0, 17, 52, 4.2),
            (8.0, 27, 45, 1.6),
            (13.0, 17, 49, 3.0),
            (18.5, 30, 52, 3.8),
            (21.5, 22, 37, 1.5),
            (27.0, 33, 52, 2.6),
            (32.5, 42, 52, 1.8),
        ):
            milieu = (haut + bas) / 2
            remplir(
                forme(
                    (x, m(haut)),
                    (x - large * 0.1, m(milieu), x - large, m(bas)),
                    (x + large * 0.25, m(bas)),
                    (x + large * 0.45, m(milieu), x, m(haut)),
                ),
                QColor(125, 78, 72, 95),
            )
            courbe(
                (x + 0.4, m(haut + 0.5)),
                (x + large * 0.6, m(milieu)),
                (x + large * 0.4, m(bas - 1)),
                QColor(255, 250, 232, 185),
                0.45,
            )
        painter.restore()
        # Corniche herbeuse de la steppe.
        for a, b in (
            ((-1, 17), (6, 15.5)),
            ((9, 18), (15, 16.5)),
            ((15, 16.5), (20, 17.5)),
        ):
            trait((a[0], m(a[1])), (b[0], m(b[1])), "#A99A55", 0.9)

    def yourte(x, y):
        remplir(
            poly([(x - 2.8, y), (x - 2.8, y - 2.0), (x + 2.8, y - 2.0), (x + 2.8, y)]),
            "#F4EBD9",
        )
        remplir(
            forme(
                (x - 3.0, y - 2.0),
                (x - 2.0, y - 4.2, x, y - 4.4),
                (x + 2.0, y - 4.2, x + 3.0, y - 2.0),
            ),
            "#D9CBB0",
        )
        trait((x - 2.8, y - 1.6), (x + 2.8, y - 1.6), "#B4493C", 0.4)
        painter.fillRect(QRectF(x - 0.6, y - 1.6, 1.2, 1.6), QColor("#A4432F"))
        disque(x, y - 4.3, 0.55, 0.3, "#7A5B3E")

    def chameau(x, y, e):
        """Chameau de Bactriane, à deux bosses."""
        brun = "#7C5636"
        painter.save()
        painter.translate(x, y)
        painter.scale(e, e)
        for dx in (-2.0, -0.9, 1.1, 2.1):
            trait((dx, -2.6), (dx + 0.2, 0), brun, 0.5)
        disque(0, -3.2, 2.7, 1.3, brun)
        for dx in (-1.1, 1.0):
            remplir(forme((dx - 1.0, -4.0), (dx, -6.6, dx + 1.0, -4.0)), brun)
        courbe((2.3, -3.2), (4.0, -2.8), (3.9, -5.8), brun, 0.95)
        disque(4.4, -6.0, 1.0, 0.6, brun)
        painter.restore()

    def plateformes(miroir=1):
        """Cité pétrolière sur pilotis, dans l'esprit de Neft Daşları (Bakou)."""
        base = 41.5

        def m(y):
            return y if miroir == 1 else 2 * base - y

        metal = "#425866"
        # Passerelle sur pieux reliant les plateformes.
        trait((55, m(39.0)), (100, m(39.0)), metal, 0.6)
        for i in range(24):
            x = 55.5 + i * 1.9
            trait((x, m(39.0)), (x, m(base)), metal, 0.25)
            trait((x, m(39.2)), (x + 1.9, m(base)), metal, 0.12)
        # Bâtiments.
        for x, w, h, couleur in (
            (60, 5.0, 3.2, "#D8D2C4"),
            (76, 6.5, 4.0, "#C7DADF"),
            (91, 4.2, 2.8, "#E2C9A4"),
        ):
            remplir(
                poly([(x, m(39)), (x, m(39 - h)), (x + w, m(39 - h)), (x + w, m(39))]),
                couleur,
            )
            for k in range(int(w)):
                trait(
                    (x + 0.6 + k, m(39 - h * 0.6)),
                    (x + 0.6 + k, m(39 - h * 0.35)),
                    metal,
                    0.35,
                )
        # Derricks en treillis.
        for x, h in ((69.0, 15.0), (86.5, 11.0), (97.0, 8.0)):
            l = h * 0.17
            trait((x - l, m(39)), (x - 0.4, m(39 - h)), metal, 0.4)
            trait((x + l, m(39)), (x + 0.4, m(39 - h)), metal, 0.4)
            for k in range(5):
                t0, t1 = k / 5, (k + 1) / 5
                w0, w1 = l * (1 - t0) + 0.4 * t0, l * (1 - t1) + 0.4 * t1
                trait((x - w0, m(39 - h * t0)), (x + w1, m(39 - h * t1)), metal, 0.18)
                trait((x + w0, m(39 - h * t0)), (x - w1, m(39 - h * t1)), metal, 0.18)
                trait((x - w0, m(39 - h * t0)), (x + w0, m(39 - h * t0)), metal, 0.18)
            trait((x - 0.9, m(39 - h)), (x + 0.9, m(39 - h)), "#C94B3C", 0.6)
        # Torchère.
        trait((81, m(39)), (81, m(30.5)), metal, 0.45)
        remplir(
            forme(
                (81, m(30.6)),
                (79.4, m(28.6), 81.6, m(26.4)),
                (81.4, m(28.2), 82.6, m(28.0)),
                (82.6, m(30.2), 81, m(30.6)),
            ),
            "#F5892D",
        )
        disque(81.1, m(29.4), 0.55, 0.9, "#FFD861")

    def flamant(x, y, e, sens=1, tete_basse=False, miroir=1):
        painter.save()
        painter.translate(x, y)
        painter.scale(e * sens, e * miroir)
        rose, rose_vif = "#F39AA3", "#E35F76"
        trait((-0.6, -5.6), (-0.9, -2.8), rose_vif, 0.4)
        trait((-0.9, -2.8), (-0.5, 0), rose_vif, 0.4)
        trait((0.8, -5.6), (2.0, -4.0), rose_vif, 0.4)
        trait((2.0, -4.0), (0.4, -3.0), rose_vif, 0.4)
        disque(0, -6.6, 2.8, 1.7, rose)
        remplir(
            forme((-2.4, -7.2), (0.5, -8.4, 2.4, -6.6), (-0.6, -5.4, -4.2, -5.6)),
            rose_vif,
        )
        cou = QPainterPath(QPointF(1.8, -7.2))
        if tete_basse:
            cou.cubicTo(5.4, -9.0, 5.4, -4.0, 4.4, -1.8)
            tete, bec = (4.4, -1.6), (3.6, 0.2)
        else:
            cou.cubicTo(5.6, -8.0, 1.0, -10.8, 3.0, -12.6)
            tete, bec = (3.4, -12.6), (5.2, -11.0)
        tracer(cou, rose, 0.85)
        disque(*tete, 0.95, 0.8, rose)
        trait(tete, bec, "#F7E6D0", 0.65)
        trait(
            ((tete[0] + bec[0] * 2) / 3, (tete[1] + bec[1] * 2) / 3), bec, sombre, 0.55
        )
        disque(tete[0], tete[1] - 0.2, 0.2, 0.2, sombre)
        painter.restore()

    flamants = (
        (20.0, 57.0, 1.0, 1, False),
        (27.5, 58.5, 0.9, -1, True),
        (12.0, 56.0, 0.8, 1, True),
    )

    # 1.2 -- Phoques de la Caspienne -------------------------------------------

    taches = [
        (alea.uniform(-13, 11), alea.uniform(-9, 0), alea.uniform(0.3, 1.0))
        for _ in range(75)
    ]

    def phoque(x, y, e, sens=1):
        """Phoque de la Caspienne allongé, tête dressée (profil vers la gauche)."""
        painter.save()
        painter.translate(x, y)
        painter.scale(e * sens, e)

        # Palmes postérieures.
        remplir(
            forme(
                (12.0, -2.6),
                (16.0, -6.4, 18.6, -5.4),
                (16.4, -2.8),
                (19.0, -0.6),
                (15.0, 0.2, 11.0, -0.8),
            ),
            "#59616A",
        )
        for by in (-5.0, -3.6, -1.2):
            trait((14.0, -2.2), (17.6, by), "#3F4750", 0.25)

        corps = QPainterPath(QPointF(-16.0, -10.4))
        corps.cubicTo(-16.2, -14.4, -11.0, -16.0, -8.4, -13.0)
        corps.cubicTo(-6.4, -10.4, -3.0, -11.0, 2.0, -9.4)
        corps.cubicTo(7.0, -7.8, 10.0, -4.4, 13.6, -2.4)
        corps.cubicTo(10.0, 0.4, 2.0, 0.8, -5.0, 0.2)
        corps.cubicTo(-10.0, -0.4, -12.6, -3.6, -12.8, -7.4)
        corps.cubicTo(-14.0, -8.4, -15.8, -9.0, -16.0, -10.4)
        remplir(corps, degrade((2, -12), (-3, 1), "#76818B", "#9AA2A6", "#E4DCC8"))

        painter.save()
        painter.setClipPath(corps, Qt.ClipOperation.IntersectClip)
        for tx, ty, r in taches:
            disque(tx, ty * 1.1 - 1.5 + tx * 0.12, r, r * 0.7, QColor(52, 60, 70, 140))
        painter.restore()

        # Liseré de soleil sur le dos.
        dos = QPainterPath(QPointF(-13.0, -14.2))
        dos.cubicTo(-10.0, -15.0, -9.0, -12.4, -7.4, -11.6)
        dos.cubicTo(-4.0, -9.6, -1.0, -10.6, 4.0, -8.4)
        dos.cubicTo(7.0, -7.0, 9.0, -5.0, 11.0, -3.8)
        tracer(dos, "#FFF2D2", 0.55)
        tracer(corps, "#46505A", 0.3)

        # Palme antérieure et griffes.
        remplir(
            forme(
                (-7.6, -4.6),
                (-4.4, -3.6, -4.0, -0.6),
                (-6.0, 1.8, -10.2, 1.4),
                (-8.0, -1.4, -7.6, -4.6),
            ),
            "#616B74",
        )
        for gx in (-9.6, -8.4, -7.2):
            trait((gx, 1.3), (gx - 0.5, 2.1), "#2D343B", 0.35)

        # Tête : museau clair, grand œil, narine et vibrisses.
        disque(-14.2, -10.4, 2.3, 1.7, "#CFC9BA")
        disque(-12.3, -12.4, 0.95, 1.0, "#12161B", contour="#B9BEC2", epaisseur=0.25)
        disque(-12.6, -12.8, 0.3, 0.3, "#FFFFFF")
        disque(-15.8, -11.0, 0.6, 0.45, "#22282E")
        courbe((-16.0, -9.6), (-14.4, -8.8), (-12.8, -9.6), "#4B535B", 0.25)
        for dx, dy in ((-3.6, -0.6), (-3.8, 1.0), (-3.0, 2.4)):
            courbe(
                (-14.6, -10.0),
                (-16.6, -10.2 + dy * 0.3),
                (-14.6 + dx, -10.0 + dy),
                "#F8F4E8",
                0.16,
            )
        for px, py in ((-14.8, -10.6), (-14.0, -10.0), (-13.4, -10.8)):
            disque(px, py, 0.16, 0.16, "#3D444B")
        disque(-9.6, -12.0, 0.3, 0.45, "#46505A")
        painter.restore()

    def phoque_nageur(x, y, e, angle):
        """Phoque en plongée, corps fuselé."""
        painter.save()
        painter.translate(x, y)
        painter.rotate(angle)
        painter.scale(e, e)
        corps = forme(
            (-12, -0.6),
            (-10.5, -4.2, -6.5, -3.4),
            (0, -6.0, 9, -1.4),
            (11, -0.6, 12.5, 0),
            (10, 1.4, 8, 1.6),
            (0, 5.4, -7, 2.8),
            (-11.5, 2.2, -12, -0.6),
        )
        remplir(
            forme(
                (11, -0.4),
                (15, -3.6, 17.4, -3.0),
                (15.0, 0.2),
                (17.4, 3.0),
                (14, 3.2, 11, 0.8),
            ),
            "#4E6670",
        )
        remplir(corps, degrade((0, -5), (0, 4), "#566D76", "#8AA2A6", "#C9D9D2"))
        painter.save()
        painter.setClipPath(corps, Qt.ClipOperation.IntersectClip)
        for tx, ty, r in taches[:35]:
            disque(
                tx * 0.9, ty * 0.6 + 1.2, r * 0.75, r * 0.55, QColor(28, 55, 66, 130)
            )
        painter.restore()
        remplir(
            forme((-4.5, 1.8), (-1.0, 3.4, 1.0, 6.6), (-3.0, 6.0, -6.0, 2.6)), "#48626C"
        )
        disque(-9.2, -1.3, 0.75, 0.75, "#0E1A20")
        disque(-9.4, -1.5, 0.22, 0.22, "#FFFFFF")
        disque(-11.6, -0.8, 0.45, 0.35, "#1C2C33")
        for dy in (-0.2, 0.9, 1.9):
            courbe((-10.8, 0.4), (-12.8, dy), (-13.6, dy + 1.2), "#D7E9E6", 0.15)
        painter.restore()

    # 1.3 -- Faune et flore sous-marines ---------------------------------------

    def esturgeon(x, y, e, voile=0):
        """Béluga (Huso huso) : écussons osseux, barbillons et queue asymétrique."""
        painter.save()
        painter.translate(x, y)
        painter.scale(e, e)

        def teinte(c):
            """Mélange avec la couleur de l'eau : effet d'éloignement."""
            a, b = QColor(c), QColor("#1B7180")
            return QColor(
                int(a.red() + (b.red() - a.red()) * voile),
                int(a.green() + (b.green() - a.green()) * voile),
                int(a.blue() + (b.blue() - a.blue()) * voile),
            )

        nageoire = teinte("#4C5F66")
        # Queue hétérocerque : lobe supérieur plus long.
        remplir(
            forme(
                (21, -1.0),
                (26, -5.0, 33.5, -9.6),
                (30.5, -3.0, 27.5, 0.4),
                (28.6, 3.0, 29.8, 5.4),
                (25, 3.0, 21, 1.2),
            ),
            nageoire,
        )
        # Dorsale, pelvienne et anale, en arrière du corps.
        remplir(
            forme((10, -4.2), (15, -8.6, 19, -7.2), (17.4, -4.6, 18, -2.0)), nageoire
        )
        remplir(
            forme((8, 4.2), (11.5, 8.0, 14.5, 7.4), (13.0, 5.0, 13.5, 3.0)), nageoire
        )
        remplir(
            forme((16, 2.8), (19, 5.6, 21.5, 5.2), (20.5, 3.4, 20.5, 1.8)), nageoire
        )

        corps = QPainterPath(QPointF(-29.0, 0.2))
        corps.cubicTo(-22, -3.2, -14, -7.0, -3, -6.6)
        corps.cubicTo(7, -6.2, 16, -2.6, 24, -1.0)
        corps.lineTo(24, 1.0)
        corps.cubicTo(15, 3.2, 6, 6.4, -5, 6.4)
        corps.cubicTo(-14, 6.4, -20, 4.8, -23, 3.2)
        corps.cubicTo(-25.5, 2.0, -28, 1.4, -29.0, 0.2)
        brosse = QLinearGradient(0, -7, 0, 7)
        for pos, c in (
            (0.0, "#344851"),
            (0.45, "#6C858A"),
            (0.7, "#C4D0C4"),
            (1.0, "#F1EAD3"),
        ):
            brosse.setColorAt(pos, teinte(c))
        remplir(corps, brosse)
        tracer(corps, teinte("#27383F"), 0.35)

        # Trois rangées d'écussons visibles : dos, flanc et ventre.
        for p0, p1, p2, n, r in (
            ((-18, -4.6), (-2, -9.6), (21, -1.4), 13, 1.15),
            ((-16, 0.4), (0, -0.8), (22, 0.0), 17, 0.8),
            ((-15, 5.0), (-2, 7.4), (9, 4.6), 9, 0.7),
        ):
            for i in range(n):
                t = i / (n - 1)
                px = (1 - t) ** 2 * p0[0] + 2 * t * (1 - t) * p1[0] + t * t * p2[0]
                py = (1 - t) ** 2 * p0[1] + 2 * t * (1 - t) * p1[1] + t * t * p2[1]
                s = r * (1 - 0.35 * t)
                remplir(
                    poly(
                        [
                            (px - s, py),
                            (px - 0.1, py - s * 0.95),
                            (px + s, py),
                            (px, py + s * 0.6),
                        ]
                    ),
                    teinte("#E6E4CE"),
                )
                trait((px - s, py), (px + s, py), teinte("#8E9A8E"), 0.2)

        # Opercule, œil, narines, grande bouche ventrale et barbillons.
        courbe((-17.4, -5.0), (-13.4, 0.4), (-17.2, 5.0), teinte("#2F4149"), 0.55)
        courbe((-22.4, 3.3), (-20.4, 1.6), (-18.6, 4.4), teinte("#3A2F33"), 0.8)
        for dx in (0.0, 1.0, 2.0, 2.9):
            courbe(
                (-25.0 + dx, 1.9 + dx * 0.4),
                (-26.0 + dx, 4.6),
                (-24.6 + dx, 6.2 + dx * 0.3),
                teinte("#D9C9AE"),
                0.3,
            )
        disque(-22.0, -1.0, 0.95, 0.95, teinte("#E8D48A"))
        disque(-22.1, -1.0, 0.55, 0.55, teinte("#101A1F"))
        disque(-24.6, -0.7, 0.28, 0.28, teinte("#22333B"))
        # Pectorale au premier plan.
        remplir(
            forme((-13, 3.6), (-7, 5.2, -4.6, 11.0), (-10, 10.0, -14.6, 5.0)), nageoire
        )
        for bx, by in ((-6.4, 9.8), (-8.4, 9.8), (-10.6, 8.8)):
            trait((-12.6, 4.6), (bx, by), teinte("#8FA3A4"), 0.2)
        painter.restore()

    def kilka(x, y, e):
        """Petit sprat de la Caspienne, proie favorite des phoques."""
        remplir(
            forme(
                (x - 2 * e, y),
                (x, y - 1.1 * e, x + 1.6 * e, y),
                (x, y + 1.1 * e, x - 2 * e, y),
            ),
            "#CFE6E4",
        )
        remplir(
            poly(
                [
                    (x + 1.4 * e, y),
                    (x + 2.8 * e, y - 0.9 * e),
                    (x + 2.8 * e, y + 0.9 * e),
                ]
            ),
            "#8FB9BD",
        )
        courbe(
            (x - 1.6 * e, y - 0.3 * e),
            (x, y - 0.8 * e),
            (x + 1.4 * e, y - 0.1 * e),
            "#3F7480",
            0.3 * e,
        )
        disque(x - 1.2 * e, y, 0.22 * e, 0.22 * e, sombre)

    def herbier(x, y, hauteur, couleur):
        for i, penche in enumerate((-3.0, -1.2, 0.6, 2.4)):
            h = hauteur * (1.0 - 0.14 * (i % 3))
            tige = QPainterPath(QPointF(x + i * 0.8, y))
            tige.cubicTo(
                x + i * 0.8 - 2.2,
                y - h * 0.35,
                x + i * 0.8 + 2.4,
                y - h * 0.65,
                x + penche,
                y - h,
            )
            tracer(tige, couleur, 0.6)
            for t in (0.3, 0.5, 0.7, 0.88):
                p = tige.pointAtPercent(t)
                courbe(
                    (p.x(), p.y()),
                    (p.x() + 1.4, p.y() - 0.4),
                    (p.x() + 2.0, p.y() - 1.6),
                    couleur,
                    0.4,
                )

    def ligne_d_eau():
        path = QPainterPath(QPointF(0, 63.0))
        for c1, c2, x, y in (
            (8, 61.0, 17, 63.0),
            (27, 65.0, 36, 63.0),
            (45, 61.0, 55, 63.0),
            (65, 65.0, 74, 63.0),
            (83, 61.0, 92, 63.0),
            (97, 64.2, 101, 63.0),
        ):
            path.quadTo(c1, c2, x, y)
        return path

    painter.save()

    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        # 1.3.1 -- Ciel clair --------------------------------------------------
        painter.fillRect(
            QRectF(0, 0, 100, HORIZON + 1),
            degrade((0, 0), (0, HORIZON), "#4E95C9", "#9CCBE3", "#F4EBD3"),
        )
        halo = QRadialGradient(QPointF(87, 10), 17)
        halo.setColorAt(0.0, QColor(255, 246, 196, 245))
        halo.setColorAt(1.0, QColor(255, 246, 196, 0))
        painter.setBrush(halo)
        painter.drawEllipse(QPointF(87, 10), 17, 17)
        disque(87, 10, 4.6, 4.6, "#FFF3B5")
        nuage(42, 9, 1.05)
        nuage(66, 18, 0.65)
        nuage(96, 25, 0.5)
        sterne(34, 23, 1.0)
        sterne(55, 12, 0.65, -1)
        sterne(50, 28, 0.42)

        # 1.3.2 -- Surface de la mer et reflets --------------------------------
        mer = QRectF(0, HORIZON, 100, 29)
        painter.fillRect(
            mer, degrade((0, HORIZON), (0, 64), "#A9CFCB", "#4FA3A8", "#1D8290")
        )
        painter.save()
        painter.setClipRect(mer, Qt.ClipOperation.IntersectClip)
        painter.save()
        painter.setOpacity(0.38)
        plateformes(-1)
        falaises(-1)
        for x, y, e, sens, bas in flamants:
            flamant(x, y, e, sens, bas, -1)
        painter.restore()
        for i in range(190):
            y = HORIZON + 1 + 25 * alea.random() ** 1.3
            x = alea.uniform(-2, 100)
            k = (y - HORIZON) / 26
            couleur = QColor(225, 248, 240, 125) if i % 3 else QColor(15, 92, 110, 110)
            trait((x, y), (x + 0.8 + 4.5 * k, y), couleur, 0.12 + 0.4 * k)
        # Scintillement à l'aplomb du soleil.
        for i in range(15):
            y = HORIZON + 0.8 + i * 1.6
            d = 1.0 + i * 0.32
            x = 87 + alea.uniform(-2, 2)
            trait((x - d, y), (x + d, y), QColor(255, 244, 190, 200), 0.25 + i * 0.025)
        painter.restore()

        # 1.3.3 -- Côte : plateau, falaises et grève de galets -----------------
        plateformes()
        falaises()
        yourte(10.0, 17.2)
        chameau(2.2, 16.6, 0.65)
        chameau(17.0, 17.0, 0.8)

        greve = forme(
            (-1, 50.0), (20, 50.5, 38, 52.0), (26, 54.0, 18, 54.0), (9, 56.5, -1, 57.0)
        )
        remplir(greve, degrade((0, 50), (0, 57), "#EBD6A9", "#BFA57C"))
        for _ in range(110):
            x, y = alea.uniform(0, 33), alea.uniform(50.6, 56)
            if greve.contains(QPointF(x, y)):
                r = alea.uniform(0.3, 0.9)
                couleur = alea.choice(("#F4EAD2", "#A58E74", "#CDB28B", "#8C8379"))
                disque(x, y, r, r * 0.62, couleur)
        courbe((38, 52.0), (20, 55.0), (-1, 57.2), "#F4FFFA", 0.6)

        for x, y, e, sens, bas in flamants:
            flamant(x, y, e, sens, bas)
            for r in (1.6, 3.0):
                courbe(
                    (x - r * e, y), (x, y + r * 0.4), (x + r * e, y), "#DDF5EF", 0.25
                )

        # 1.3.4 -- Monde sous-marin --------------------------------------------
        fond = ligne_d_eau()
        fond.lineTo(101, 101)
        fond.lineTo(-1, 101)
        fond.closeSubpath()
        remplir(
            fond, degrade((0, 62), (0, 100), "#2C9A9C", "#146A7B", "#0A3D55", "#072B41")
        )
        painter.save()
        painter.setClipPath(fond, Qt.ClipOperation.IntersectClip)
        for x, w in ((14, 4), (33, 7), (58, 3), (72, 8), (92, 4)):
            remplir(
                poly([(x, 61), (x + w, 61), (x - 9 + w * 1.6, 101), (x - 17, 101)]),
                QColor(190, 250, 225, 24),
            )
        # Fond sableux, coquillages et herbiers.
        remplir(
            forme(
                (-1, 95.0),
                (16, 90.5, 34, 95.5),
                (52, 99.0, 70, 93.5),
                (86, 89.5, 101, 93.0),
                (101, 101),
                (-1, 101),
            ),
            degrade((0, 91), (0, 101), "#A99C72", "#5E6650"),
        )
        herbier(3.0, 97.0, 17.0, "#4E8C5A")
        herbier(10.0, 99.0, 11.0, "#6FA35C")
        herbier(88.0, 95.0, 14.0, "#57945C")
        herbier(95.0, 97.0, 20.0, "#3C7858")
        for x, y in ((21, 96), (27, 98.5), (47, 98), (63, 97), (77, 95), (82, 98)):
            remplir(
                forme(
                    (x - 1.6, y + 0.6),
                    (x - 1.4, y - 1.6, x, y - 1.6),
                    (x + 1.4, y - 1.6, x + 1.6, y + 0.6),
                ),
                "#E4D5B4",
            )
            for dx in (-1.0, 0.0, 1.0):
                trait((x, y + 0.5), (x + dx, y - 1.2), "#A8936F", 0.18)
        painter.restore()

        # 1.3.5 -- Rocher, continu de part et d'autre de la surface ------------
        rocher = forme(
            (40.0, 68.0),
            (44.0, 63.0),
            (47.0, 55.0),
            (54.0, 51.5),
            (66.0, 52.5),
            (72.0, 49.5),
            (86.0, 51.0),
            (92.0, 57.0),
            (96.0, 63.0),
            (93.0, 70.0),
            (82.0, 68.5),
            (74.0, 73.0),
            (62.0, 69.0),
            (52.0, 72.0),
        )
        remplir(rocher, degrade((0, 50), (0, 72), "#CDBA98", "#8E7C68", "#4A4B48"))
        painter.save()
        painter.setClipPath(rocher, Qt.ClipOperation.IntersectClip)
        for a, b in (
            ((47, 55), (58, 70)),
            ((66, 52.5), (70, 72)),
            ((86, 51), (80, 68)),
            ((54, 58), (68, 60)),
            ((76, 58), (94, 61)),
        ):
            trait(a, b, QColor(60, 48, 40, 140), 0.45)
        trait((55, 52), (65, 53), "#EFE0BD", 1.1)
        trait((73, 50), (85, 51.3), "#EFE0BD", 1.1)
        # Partie immergée : voile d'eau et algues.
        painter.fillRect(QRectF(38, 63.0, 62, 12), QColor(18, 110, 125, 140))
        for _ in range(55):
            x = alea.uniform(42, 95)
            long = alea.uniform(1.0, 5.0)
            derive = alea.uniform(-1.8, 1.0)
            courbe(
                (x, 63.3),
                (x - derive, 63.3 + long * 0.5),
                (x + derive, 63.3 + long),
                alea.choice(("#3E7A4C", "#578A48", "#2E6650")),
                alea.uniform(0.3, 0.65),
            )
        painter.restore()

        # 1.3.6 -- Phoques au soleil -------------------------------------------
        disque(63.0, 53.2, 13.0, 1.4, QColor(50, 38, 30, 90))
        disque(83.0, 51.6, 8.0, 1.0, QColor(50, 38, 30, 90))
        phoque(82.0, 50.8, 0.62, -1)
        phoque(61.0, 52.4, 1.0)

        # Surface : écume autour du rocher et ligne de flottaison.
        surface = ligne_d_eau()
        tracer(surface, "#DFFBF1", 0.75)
        for x, l in ((40, 8), (56, 6), (68, 9), (88, 10)):
            courbe((x, 63.6), (x + l / 2, 61.8), (x + l, 63.4), "#FFFFFF", 0.85)

        # 1.3.7 -- Vie sous la surface -----------------------------------------
        esturgeon(79.0, 77.5, 0.48, 0.5)
        for x, y, e in (
            (13, 70, 1.0),
            (19, 68, 0.85),
            (20, 73.5, 1.1),
            (26, 70.5, 0.9),
            (27.5, 75.5, 0.8),
            (33, 72.5, 1.0),
            (9, 75, 0.75),
            (34, 68, 0.7),
            (15, 78, 0.65),
        ):
            kilka(x, y, e)
        phoque_nageur(16.0, 85.5, 0.82, 17)
        esturgeon(61.0, 85.0, 1.02)

        for x, y, r in (
            (6.5, 80, 0.7),
            (7.4, 76.5, 0.45),
            (6.2, 72.5, 0.55),
            (92, 72, 0.5),
            (90.8, 68.5, 0.35),
            (37, 80, 0.4),
        ):
            disque(x, y, r, r, QColor(210, 250, 245, 55), contour="#C9F3EC")
        for _ in range(70):
            x, y = alea.uniform(1, 99), alea.uniform(66, 93)
            disque(x, y, 0.18, 0.18, QColor(215, 245, 225, 95))

    finally:
        painter.restore()
