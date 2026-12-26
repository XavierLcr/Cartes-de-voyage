################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.189 – Republic of the Congo                                              #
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


def draw_republic_of_the_congo_icon(
    painter: QPainter,
    centre: QPointF,
    taille: float,
):
    """Basilique Sainte-Anne, sapeur, gorille et fleuve Congo.

    Horizon à y = 40, point de fuite de la basilique sur cet horizon, soleil en
    haut à gauche (ombres portées vers la droite).
    """

    HORIZON = 40.0
    FUITE = (110.0, HORIZON)
    blanc = "#FFF8EA"
    noir = "#1C1A1E"
    vert_toit = "#1F8A6B"
    brique = "#B96A48"
    brique_sombre = "#83422F"
    cuivre = "#A65F34"
    peau = "#6F3F2A"
    peau_claire = "#94583A"

    # Graine fixe : tuiles, gravillons et vaguelettes toujours identiques.
    alea = random.Random(189)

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

    def disque(x, y, rx, ry, couleur, contour=None, epaisseur=0.25):
        painter.setBrush(QColor(couleur))
        if contour is None:
            painter.setPen(Qt.PenStyle.NoPen)
        else:
            painter.setPen(stylo(contour, epaisseur))
        painter.drawEllipse(QPointF(x, y), rx, ry)
        painter.setPen(Qt.PenStyle.NoPen)

    def ogive(x, y_pied, demi, y_sommet):
        """Arc brisé fermé, silhouette caractéristique de Sainte-Anne."""
        h = y_pied - y_sommet
        path = QPainterPath(QPointF(x - demi, y_pied))
        path.cubicTo(
            x - demi, y_pied - h * 0.48, x - demi * 0.6, y_sommet + h * 0.2, x, y_sommet
        )
        path.cubicTo(
            x + demi * 0.6,
            y_sommet + h * 0.2,
            x + demi,
            y_pied - h * 0.48,
            x + demi,
            y_pied,
        )
        path.closeSubpath()
        return path

    # 1.1 -- Ciel, fleuve et oiseaux -------------------------------------------

    def nuage(x, y, e):
        for dx, dy, r in (
            (-4.8, 0.4, 2.5),
            (-1.4, -1.3, 3.7),
            (2.8, -0.4, 3.0),
            (5.6, 0.7, 1.9),
        ):
            disque(x + dx * e, y + dy * e, r * e, r * e * 0.7, "#F1D9CF")
            disque(
                x + (dx - 0.4) * e,
                y + (dy - 0.5) * e,
                r * e * 0.84,
                r * e * 0.57,
                "#FFF7EC",
            )

    def perroquet(x, y, e, sens=1):
        """Perroquet gris du Gabon : face blanche et queue rouge."""
        painter.save()
        painter.translate(x, y)
        painter.scale(e * sens, e)
        remplir(
            forme((-0.5, -0.8), (-1.5, -6.0, -7.0, -7.4), (-5.0, -3.0, -3.0, 0.2)),
            "#6F7880",
        )
        remplir(poly([(-3.4, -0.2), (-8.6, -0.6), (-8.0, 2.0), (-3.0, 1.4)]), "#D8352F")
        disque(0, 0.3, 3.9, 2.0, "#8D969D")
        remplir(
            forme((0.2, -0.5), (1.6, -6.4, 6.4, -8.2), (4.6, -3.0, 2.8, 0.4)), "#A8B0B5"
        )
        for dx in (0.0, 1.2, 2.4):
            trait(
                (6.4 - dx, -8.2 + dx * 0.4),
                (4.6 - dx, -5.6 + dx * 0.6),
                "#565F67",
                0.35,
            )
        disque(3.8, -0.6, 2.0, 1.8, "#9AA3A9")
        disque(4.6, -0.8, 1.05, 0.95, blanc)
        disque(4.8, -0.9, 0.38, 0.38, noir)
        remplir(forme((5.4, -1.6), (7.6, -1.0, 6.3, 1.4), (6.0, 0.0, 5.3, 0.4)), noir)
        painter.restore()

    def pirogue(x, y, e, miroir=1):
        """Pirogue effilée du fleuve, menée debout à la longue pagaie."""
        painter.save()
        painter.translate(x, y)
        painter.scale(e, e * miroir)
        remplir(
            forme(
                (-13, -2.4),
                (-9, -0.6),
                (9, -0.6),
                (14, -3.0),
                (10, 1.4, 4, 1.4),
                (-6, 1.4),
                (-10, 1.2, -13, -2.4),
            ),
            "#5B3423",
        )
        courbe((-13, -2.4), (0, 0.4), (14, -3.0), "#C2854F", 0.6)
        # Piroguier.
        trait((2.6, -0.8), (3.6, -4.6), "#263E66", 1.3)
        trait((5.6, -0.8), (4.2, -4.6), "#263E66", 1.3)
        remplir(poly([(2.6, -4.4), (2.4, -9.0), (5.6, -9.0), (5.0, -4.4)]), "#E9A227")
        disque(4.1, -10.4, 1.25, 1.4, peau)
        disque(4.2, -11.4, 1.7, 0.6, "#D8BD7C")
        trait((-0.4, -10.6), (8.6, 2.2), "#8A5A34", 0.5)
        trait((2.8, -8.2), (1.0, -8.6), peau, 0.95)
        trait((5.2, -8.2), (4.0, -4.4), peau, 0.95)
        painter.restore()

    def rive_lointaine(miroir=1):
        def m(y):
            return y if miroir == 1 else 2 * HORIZON - y

        remplir(
            forme(
                (-1, m(40)),
                (-1, m(33)),
                (10, m(28), 22, m(34)),
                (38, m(29), 54, m(35)),
                (68, m(27), 82, m(33)),
                (92, m(30), 101, m(32)),
                (101, m(40)),
            ),
            "#6E9E91",
        )
        x = -1.0
        i = 0
        while x < 101:
            h = 2.2 + 1.6 * abs(math.sin(i * 1.7))
            disque(
                x, m(40 - h * 0.55), 2.1, h * 0.62, "#3F765D" if i % 3 else "#336750"
            )
            x += 2.4
            i += 1

    # 1.2 -- Basilique Sainte-Anne ---------------------------------------------

    def bezier(t, p0, p1, p2, p3):
        u = 1 - t
        return (
            u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0],
            u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1],
        )

    def versant(t, k):
        """Point du toit : t monte le long de l'ogive, k recule vers la fuite."""
        x, y = bezier(t, (35, 65), (34.5, 49), (30, 36), (23, 25))
        return (x + (FUITE[0] - x) * k, y + (FUITE[1] - y) * k)

    def recul(p, k):
        return (p[0] + (FUITE[0] - p[0]) * k, p[1] + (FUITE[1] - p[1]) * k)

    def campanile():
        """Clocher élancé, couvert d'écailles de céramique."""
        fleche = poly([(46.6, 62), (48.2, 30), (50.5, 6), (52.8, 30), (54.4, 62)])
        remplir(fleche, degrade((46.6, 0), (54.4, 0), "#43B392", vert_toit, "#0F5446"))
        painter.save()
        painter.setClipPath(fleche, Qt.ClipOperation.IntersectClip)
        for j in range(34):
            y = 9 + j * 1.6
            for i in range(8):
                x = 45.5 + i * 1.35 + (j % 2) * 0.67
                courbe((x, y), (x + 0.67, y + 1.1), (x + 1.35, y), "#8FDCC0", 0.16)
        painter.restore()
        remplir(ogive(50.5, 33, 1.0, 26.5), "#123B35")
        trait((50.5, 6.5), (50.5, 1.8), "#E8C15A", 0.55)
        trait((49.1, 3.4), (51.9, 3.4), "#E8C15A", 0.55)

    def toit():
        k_fond = 0.34
        ts = [i / 18 for i in range(19)]
        pan = poly(
            [versant(t, 0) for t in ts] + [versant(t, k_fond) for t in reversed(ts)]
        )
        remplir(pan, degrade((23, 25), (56, 62), "#3FB08D", vert_toit, "#105949"))
        # Tuiles vernissées, dont les teintes varient.
        teintes = ("#2C9A78", "#187459", "#4DB996", "#21856B", "#6CC7A4")
        for i in range(30):
            for j in range(22):
                if alea.random() < 0.55:
                    t0, t1 = i / 30, (i + 0.85) / 30
                    k0, k1 = k_fond * j / 22, k_fond * (j + 0.8) / 22
                    remplir(
                        poly(
                            [
                                versant(t0, k0),
                                versant(t0, k1),
                                versant(t1, k1),
                                versant(t1, k0),
                            ]
                        ),
                        alea.choice(teintes),
                    )
        for i in range(1, 15):
            trait(versant(i / 15, 0), versant(i / 15, k_fond), "#0E4C40", 0.2)
        # Lucarnes en ogive, dans la perspective du toit.
        for k in (0.045, 0.125, 0.205):
            g, d = versant(0.2, k), versant(0.2, k + 0.045)
            s = versant(0.44, k + 0.02)
            s = (s[0] + 1.6, s[1] + 0.4)
            baie = forme(g, (g[0] + 0.3, s[1] + 3.0, *s), (d[0] + 0.4, s[1] + 2.6, *d))
            remplir(baie, "#14322E")
            tracer(baie, "#E9D8B4", 0.5)
        # Faîtage et rive arrière.
        trait(versant(1, 0), versant(1, k_fond), "#E9D8B4", 0.8)
        arriere = QPainterPath(QPointF(*versant(0, k_fond)))
        for t in ts[1:]:
            arriere.lineTo(*versant(t, k_fond))
        tracer(arriere, "#0C4338", 0.7)

        # Bas-côté en brique, percé de fenêtres pointues.
        sol_avant = (35.0, 72.0)
        remplir(
            poly([(35, 65), versant(0, k_fond), recul(sol_avant, k_fond), sol_avant]),
            degrade((35, 0), (57, 0), brique, brique_sombre),
        )
        for i in range(6):
            k0, k1 = 0.02 + i * 0.053, 0.046 + i * 0.053
            g, d = recul(sol_avant, k0), recul(sol_avant, k1)
            haut = 5.2 * (g[1] - HORIZON) / 32
            remplir(
                forme(
                    g,
                    (g[0], g[1] - haut),
                    ((g[0] + d[0]) / 2, g[1] - haut * 1.55, d[0], d[1] - haut),
                    d,
                ),
                "#3A2421",
            )
        trait((35, 65), versant(0, k_fond), "#E9D8B4", 0.7)

    def facade():
        """Grand arc brisé de brique, claustra et portes de cuivre ciselé."""
        remplir(ogive(23, 72, 13.4, 23.2), vert_toit)
        tracer(ogive(23, 72, 13.4, 23.2), "#0E4C40", 0.45)
        remplir(
            ogive(23, 72, 11.6, 26.5),
            degrade((11, 0), (35, 0), "#DA8D62", brique, brique_sombre),
        )
        mur = ogive(23, 72, 11.6, 26.5)
        painter.save()
        painter.setClipPath(mur, Qt.ClipOperation.IntersectClip)
        for j in range(33):
            y = 27 + j * 1.45
            trait((10, y), (36, y), QColor(246, 210, 170, 105), 0.14)
            for i in range(10):
                x = 10 + i * 2.8 + (j % 2) * 1.4
                trait((x, y), (x, y + 1.45), QColor(246, 210, 170, 90), 0.14)
        painter.restore()

        # Claustra : résille de losanges laissant passer la lumière.
        claustra = ogive(23, 56.5, 7.2, 32)
        remplir(claustra, "#4B2A2A")
        painter.save()
        painter.setClipPath(claustra, Qt.ClipOperation.IntersectClip)
        for i in range(-14, 15):
            x = 23 + i * 2.5
            trait((x - 14, 30), (x + 14, 58), "#EBCB9C", 0.38)
            trait((x + 14, 30), (x - 14, 58), "#EBCB9C", 0.38)
        painter.restore()
        tracer(claustra, "#F1DDB8", 0.8)
        trait((23, 32), (23, 56.5), "#F1DDB8", 0.55)
        disque(23, 42.5, 2.7, 2.7, "#4B2A2A", contour="#F1DDB8", epaisseur=0.6)
        trait((23, 40.6), (23, 44.6), "#E8C15A", 0.45)
        trait((21.6, 41.9), (24.4, 41.9), "#E8C15A", 0.45)

        # Auvent et trois portes de cuivre.
        remplir(
            poly([(12.2, 59.3), (33.8, 59.3), (35.0, 61.0), (11.0, 61.0)]), "#F1DDB8"
        )
        painter.fillRect(QRectF(11.6, 61.0, 22.8, 0.9), QColor(70, 30, 25, 120))
        for x, demi, haut in ((16.2, 2.5, 62.8), (23.0, 3.2, 62.0), (29.8, 2.5, 62.8)):
            remplir(ogive(x, 72, demi + 0.7, haut - 0.9), "#F1DDB8")
            porte = ogive(x, 72, demi, haut)
            remplir(
                porte,
                degrade((x - demi, 0), (x + demi, 0), "#D98E55", cuivre, "#6E3B22"),
            )
            trait((x, haut + 0.4), (x, 72), "#4E2715", 0.3)
            for dx in (-demi * 0.5, demi * 0.5):
                for y in (66.2, 68.4, 70.6):
                    disque(
                        x + dx,
                        y,
                        demi * 0.24,
                        0.7,
                        "#B9713F",
                        contour="#5C2F1A",
                        epaisseur=0.18,
                    )

        # Croix sommitale.
        trait((23, 23.4), (23, 17.6), "#E8C15A", 0.75)
        trait((21.0, 19.5), (25.0, 19.5), "#E8C15A", 0.75)

        # Emmarchement du parvis.
        for i, couleur in enumerate(("#E4D3BA", "#CDB99F", "#B39F87")):
            y, d = 72 + i * 1.25, 13.4 + i * 1.5
            painter.fillRect(QRectF(23 - d, y, 2 * d, 1.25), QColor(couleur))
            trait((23 - d, y), (23 + d, y), "#F8EEDC", 0.25)

    def drapeau(x, y):
        """Drapeau congolais flottant : diagonale jaune entre vert et rouge."""
        trait((x, y), (x, y - 25), "#D9DDE0", 0.55)
        disque(x, y - 25.3, 0.6, 0.6, "#E8C15A")
        contour = forme(
            (x, y - 24.5),
            (x + 3, y - 26.3, x + 6, y - 24.5),
            (x + 9, y - 22.8, x + 11.5, y - 24.0),
            (x + 11.5, y - 16.8),
            (x + 9, y - 15.4, x + 6, y - 17.2),
            (x + 3, y - 19.0, x, y - 17.2),
        )
        remplir(contour, "#DC241F")
        painter.save()
        painter.setClipPath(contour, Qt.ClipOperation.IntersectClip)
        remplir(
            poly(
                [(x, y - 30), (x + 11.5, y - 30), (x + 11.5, y - 24.0), (x, y - 16.8)]
            ),
            "#FBDE4A",
        )
        remplir(
            poly([(x, y - 30), (x + 7.6, y - 30), (x + 7.6, y - 25), (x, y - 20.2)]),
            "#009543",
        )
        painter.restore()

    # 1.3 -- Sapeur ------------------------------------------------------------

    def sapeur(miroir=1):
        """Membre de la SAPE : élégance soignée des pieds au chapeau."""
        rose, rose_ombre, rose_clair = "#E2447E", "#A92760", "#F77FA8"
        sol = 95.0
        painter.save()
        painter.translate(0, sol)
        painter.scale(1, miroir)
        painter.translate(0, -sol)

        # Canne.
        trait((68.0, 70.0), (65.6, 95.0), "#3B2118", 0.9)
        disque(68.0, 69.6, 1.2, 1.1, "#E8C15A")

        # Jambes croisant la pose, pli de pantalon marqué.
        remplir(poly([(73.5, 70), (78.2, 70), (75.0, 92.5), (71.4, 92.2)]), rose)
        remplir(poly([(77.6, 70), (82.6, 70), (86.6, 91.2), (83.0, 92.0)]), rose_ombre)
        trait((75.8, 72), (73.2, 91.5), rose_clair, 0.35)
        trait((80.4, 72), (84.8, 90.8), rose_clair, 0.35)
        # Chaussettes et souliers bicolores.
        trait((73.1, 92.2), (73.0, 93.4), "#F6C63C", 2.4)
        trait((84.9, 91.6), (85.2, 92.8), "#F6C63C", 2.4)
        for bx, by, s in ((73.0, 94.0, -1), (85.4, 93.6, 1)):
            chaussure = forme(
                (bx - 1.8 * s, by - 1.2),
                (bx + 2.0 * s, by - 1.4, bx + 4.6 * s, by + 0.6),
                (bx + 4.8 * s, by + 1.4),
                (bx - 1.9 * s, by + 1.4),
            )
            remplir(chaussure, "#3A1D18")
            remplir(
                forme(
                    (bx - 0.2 * s, by - 0.9),
                    (bx + 2.0 * s, by - 0.8, bx + 2.4 * s, by + 1.2),
                    (bx + 0.2 * s, by + 1.2),
                ),
                blanc,
            )
            trait((bx - 1.6 * s, by - 0.6), (bx - 0.8 * s, by - 0.8), "#FFFFFF", 0.3)

        # Veste cintrée.
        veste = forme(
            (71.8, 52.0),
            (78.0, 49.5, 84.6, 52.0),
            (83.4, 60.0, 82.0, 63.0),
            (85.0, 73.0),
            (78.0, 71.0, 72.0, 73.0),
            (73.8, 63.0),
            (72.4, 59.0, 71.8, 52.0),
        )
        remplir(veste, degrade((71, 0), (85, 0), rose_clair, rose, rose_ombre))
        tracer(veste, "#7E1845", 0.3)
        # Chemise, gilet, cravate et revers.
        remplir(poly([(75.2, 50.8), (80.8, 50.8), (78.4, 66.0)]), blanc)
        remplir(
            poly([(75.8, 56.5), (80.0, 56.5), (78.6, 68.6), (77.2, 68.6)]), "#F6C63C"
        )
        remplir(
            poly(
                [(77.4, 51.6), (78.8, 51.6), (79.0, 59.5), (78.0, 61.4), (77.0, 59.5)]
            ),
            "#1F6F78",
        )
        for y in (53.5, 56.0, 58.5):
            disque(78.0, y, 0.3, 0.3, blanc)
        remplir(
            poly(
                [(75.2, 50.8), (73.6, 55.0), (75.0, 55.8), (74.4, 57.0), (78.0, 65.5)]
            ),
            rose_ombre,
        )
        remplir(
            poly(
                [(80.8, 50.8), (82.8, 55.0), (81.3, 55.8), (82.0, 57.0), (78.6, 65.5)]
            ),
            "#8C1E4F",
        )
        for y in (63.5, 66.5):
            disque(77.9, y, 0.45, 0.45, "#7A4A12")
        remplir(
            poly(
                [
                    (81.0, 58.6),
                    (82.0, 56.8),
                    (82.7, 58.2),
                    (83.4, 57.2),
                    (83.2, 59.4),
                    (81.0, 59.6),
                ]
            ),
            "#40B7C2",
        )

        # Bras à la canne, puis main au revers.
        for points in (
            ((73.0, 53.0), (67.6, 61.5), (68.2, 68.6)),
            ((83.6, 53.0), (89.4, 60.5), (81.8, 61.0)),
        ):
            bras = QPainterPath(QPointF(*points[0]))
            bras.lineTo(*points[1])
            bras.lineTo(*points[2])
            tracer(bras, "#7E1845", 4.3)
            tracer(bras, rose, 3.6)
        trait((68.2, 67.6), (68.2, 68.8), blanc, 3.3)
        trait((83.2, 60.9), (82.2, 61.0), blanc, 3.3)
        disque(68.1, 70.0, 1.5, 1.35, peau)
        disque(80.9, 61.0, 1.45, 1.35, peau)

        # Cou, col, nœud et tête.
        painter.fillRect(QRectF(76.4, 47.0, 3.3, 4.4), QColor(peau))
        remplir(poly([(75.2, 49.4), (78.0, 52.2), (76.0, 53.2)]), blanc)
        remplir(poly([(80.8, 49.4), (78.0, 52.2), (80.0, 53.2)]), blanc)
        disque(78.0, 44.2, 4.0, 4.7, peau)
        disque(73.9, 44.6, 0.85, 1.15, peau)
        courbe((75.0, 41.6), (74.9, 44.0), (75.8, 45.8), peau_claire, 0.5)
        # Lunettes rondes, nez, barbe taillée et sourire.
        for x in (76.3, 79.9):
            disque(x, 43.6, 1.35, 1.1, "#15252D", contour="#E8C15A", epaisseur=0.35)
            trait((x - 0.6, 43.3), (x - 0.1, 42.9), "#9FD6E0", 0.3)
        trait((77.65, 43.4), (78.55, 43.4), "#E8C15A", 0.35)
        courbe((78.1, 44.4), (79.0, 46.2), (77.6, 46.3), "#4A281B", 0.35)
        courbe((74.8, 46.0), (78.0, 52.0), (81.4, 46.2), noir, 1.0)
        courbe((76.6, 47.3), (78.2, 48.6), (79.8, 47.1), blanc, 0.55)

        # Chapeau à ruban et plume.
        remplir(
            forme(
                (74.0, 40.2),
                (74.0, 34.4, 76.8, 35.2),
                (78.2, 36.2, 79.6, 35.2),
                (82.4, 34.6, 82.2, 40.2),
            ),
            "#F6C63C",
        )
        painter.fillRect(QRectF(74.1, 38.3, 8.0, 1.7), QColor("#1F6F78"))
        courbe((72.0, 40.6), (78.0, 38.8), (84.6, 40.0), "#E2A91F", 1.5)
        courbe((81.3, 38.8), (83.6, 36.0), (86.0, 34.6), "#D8352F", 0.7)
        painter.restore()

    # 1.4 -- Gorille et végétation ---------------------------------------------

    def feuille(x, y, longueur, largeur, angle, couleur):
        painter.save()
        painter.translate(x, y)
        painter.rotate(angle)
        limbe = forme(
            (0, 0),
            (longueur * 0.45, -largeur, longueur, 0),
            (longueur * 0.45, largeur, 0, 0),
        )
        remplir(limbe, couleur)
        courbe(
            (0, 0),
            (longueur * 0.5, -largeur * 0.08),
            (longueur * 0.94, 0),
            "#A9D183",
            0.35,
        )
        for i in range(1, 6):
            px = longueur * i / 7
            for s in (-1, 1):
                trait(
                    (px, 0),
                    (
                        px + longueur * 0.1,
                        s * largeur * 0.33 * math.sin(math.pi * i / 7),
                    ),
                    "#78AE62",
                    0.18,
                )
        painter.restore()

    poils = [
        (alea.uniform(-13, 13), alea.uniform(-4, 17), alea.uniform(-0.6, 0.6))
        for _ in range(150)
    ]

    def gorille():
        """Gorille des plaines de l'Ouest, à la calotte brun-roux."""
        painter.save()
        painter.translate(14.5, 84.5)
        corps = forme(
            (-15, 20),
            (-15.5, 6.0, -8.5, 1.5),
            (0, -2.0, 9.0, 2.0),
            (15.5, 7.0, 14.0, 20),
        )
        remplir(corps, degrade((-14, 0), (14, 8), "#62605F", "#3C3A3C", "#222125"))
        painter.save()
        painter.setClipPath(corps, Qt.ClipOperation.IntersectClip)
        for x, y, d in poils:
            courbe(
                (x, y),
                (x + d, y + 1.3),
                (x + d * 2, y + 2.4),
                QColor(150, 144, 140, 130),
                0.25,
            )
        painter.restore()

        # Crâne haut et oreilles.
        for s in (-1, 1):
            disque(s * 8.3, -4.0, 2.0, 2.5, "#2C282A", contour="#1D1A1C")
            disque(s * 8.4, -4.0, 0.9, 1.3, "#5A4440")
        tete = forme(
            (-8.6, -2.0),
            (-9.6, -11.0, -4.0, -14.2),
            (0, -17.2, 4.0, -14.2),
            (9.6, -11.0, 8.6, -2.0),
            (7.5, 7.0, 0, 7.6),
            (-7.5, 7.0, -8.6, -2.0),
        )
        remplir(tete, "#343034")
        remplir(
            forme(
                (-6.6, -9.0),
                (-7.0, -13.0, -3.4, -14.2),
                (0, -16.6, 3.4, -14.2),
                (7.0, -13.0, 6.6, -9.0),
                (0, -12.0, -6.6, -9.0),
            ),
            "#7C4A30",
        )
        for i in range(13):
            x = -4.8 + i * 0.8
            trait(
                (x, -10.6 - 0.4 * (i % 2)),
                (x * 0.72, -13.6 - 0.5 * (i % 3)),
                "#A56A42",
                0.25,
            )
        # Masque facial, arcade sourcilière, yeux, narines et bouche.
        remplir(
            forme(
                (-6.2, -6.0),
                (-6.8, -9.6, -2.8, -8.8),
                (0, -7.8, 2.8, -8.8),
                (6.8, -9.6, 6.2, -6.0),
                (6.6, -1.0, 4.6, 0.0),
                (7.0, 5.6, 0, 6.2),
                (-7.0, 5.6, -4.6, 0.0),
                (-6.6, -1.0, -6.2, -6.0),
            ),
            "#1F1C20",
        )
        courbe((-6.4, -6.6), (-3.4, -9.6), (-0.4, -6.8), "#5A5358", 1.3)
        courbe((0.4, -6.8), (3.4, -9.6), (6.4, -6.6), "#5A5358", 1.3)
        for x in (-2.9, 2.9):
            disque(x, -5.1, 1.25, 0.9, "#6B3A1E")
            disque(x, -5.0, 0.65, 0.65, "#0D0B0C")
            disque(x - 0.3, -5.4, 0.25, 0.25, "#FFFFFF")
        disque(0, 1.6, 4.9, 4.1, "#3A3539")
        for x, s in ((-1.7, -1), (1.7, 1)):
            remplir(
                forme(
                    (x - 0.4 * s, -0.8),
                    (x + 1.6 * s, -1.2, x + 1.5 * s, 0.9),
                    (x - 0.2 * s, 1.2, x - 0.4 * s, -0.8),
                ),
                "#0D0B0C",
            )
        courbe((-2.8, -1.4), (0, -3.0), (2.8, -1.4), "#6A6268", 0.45)
        courbe((-3.4, 3.9), (0, 3.0), (3.4, 3.9), "#0D0B0C", 0.55)
        courbe((-2.2, 5.1), (0, 5.6), (2.2, 5.1), "#6A6268", 0.35)

        # Main tenant une tige.
        courbe((8.5, 18), (9.0, 7.0), (13.5, -1.0), "#5E8A3C", 0.9)
        courbe((-2.0, 17), (2.0, 10.0), (8.4, 11.5), "#2A272A", 5.6)
        disque(9.3, 11.4, 2.9, 2.4, "#242125")
        for dy in (-1.3, 0.0, 1.3):
            courbe(
                (8.2, 11.4 + dy), (10.6, 10.8 + dy), (12.0, 11.8 + dy), "#4E474C", 0.85
            )
        painter.restore()

    painter.save()

    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        # 2.1 -- Ciel équatorial ------------------------------------------------
        painter.fillRect(
            QRectF(0, 0, 100, HORIZON + 1),
            degrade((0, 0), (0, HORIZON), "#3F86C4", "#8FC0DC", "#F8DDB6"),
        )
        halo = QRadialGradient(QPointF(7, 9), 17)
        halo.setColorAt(0.0, QColor(255, 236, 170, 245))
        halo.setColorAt(1.0, QColor(255, 236, 170, 0))
        painter.setBrush(halo)
        painter.drawEllipse(QPointF(7, 9), 17, 17)
        disque(7, 9, 4.3, 4.3, "#FFE89A")
        nuage(38, 16, 0.9)
        nuage(74, 11, 1.15)
        nuage(94, 25, 0.6)
        perroquet(68, 23, 0.95, -1)
        perroquet(88, 18, 0.7, -1)
        perroquet(39, 8, 0.55)

        # 2.2 -- Fleuve Congo, reflets et rapides ------------------------------
        eau = QRectF(0, HORIZON, 100, 23)
        painter.fillRect(
            eau, degrade((0, HORIZON), (0, 63), "#D9C6A0", "#8E9C86", "#56766E")
        )
        painter.save()
        painter.setClipRect(eau, Qt.ClipOperation.IntersectClip)
        painter.save()
        painter.setOpacity(0.42)
        rive_lointaine(-1)
        pirogue(64.0, 51.0, 0.68, -1)
        painter.restore()
        for i in range(120):
            y = HORIZON + 0.8 + 21 * alea.random()
            x = alea.uniform(-2, 100)
            k = (y - HORIZON) / 22
            couleur = QColor(255, 236, 200, 140) if i % 3 else QColor(40, 82, 76, 130)
            trait((x, y), (x + 1.0 + 4.2 * k, y), couleur, 0.12 + 0.35 * k)
        painter.restore()
        rive_lointaine()
        # Rochers et écume des rapides.
        for x, y, e in (
            (88, 46.5, 0.6),
            (96, 50, 0.9),
            (84, 55, 1.0),
            (97, 58, 1.2),
            (59, 44.5, 0.4),
        ):
            remplir(
                forme(
                    (x - 3.6 * e, y),
                    (x - 1.5 * e, y - 3.2 * e, x + 0.8 * e, y - 2.2 * e),
                    (x + 3.6 * e, y - 1.6 * e, x + 3.8 * e, y),
                ),
                "#5F5148",
            )
            for dx, dy, r in (
                (-3.6, 0.3, 1.3),
                (-1.4, 0.7, 1.8),
                (1.4, 0.5, 1.6),
                (3.8, 0.2, 1.2),
                (6.0, 0.6, 0.8),
            ):
                disque(x + dx * e, y + dy * e, r * e, r * e * 0.45, "#F4FBF4")
        pirogue(64.0, 51.0, 0.68)

        # 2.3 -- Berge de latérite et parvis -----------------------------------
        sol = forme(
            (-1, 60), (25, 58, 55, 62.0), (80, 65.0, 101, 61.5), (101, 101), (-1, 101)
        )
        remplir(sol, degrade((0, 60), (0, 100), "#C9774B", "#B45A39", "#8E3F2C"))
        painter.save()
        painter.setClipPath(sol, Qt.ClipOperation.IntersectClip)
        # Allées convergeant vers l'horizon, puis gravillons.
        for x in range(-60, 181, 22):
            trait((x, 101), FUITE, QColor(240, 180, 130, 75), 0.4)
        for y in (64, 69, 76, 85, 97):
            trait((-1, y), (101, y), QColor(110, 45, 30, 60), 0.3)
        for _ in range(260):
            x, y = alea.uniform(0, 100), alea.uniform(62, 100)
            r = 0.12 + (y - 60) / 100
            couleur = alea.choice(("#E5A071", "#8A3B29", "#D28358"))
            disque(x, y, r, r * 0.55, couleur)
        painter.restore()
        courbe((-1, 60), (25, 58), (55, 62.0), "#6F9A45", 1.5)
        courbe((55, 62.0), (80, 65.0), (101, 61.5), "#6F9A45", 1.5)

        # Arbres de la berge, derrière les bâtiments.
        for x, y, r in ((2, 56, 6.5), (8, 60, 5.0), (60, 60.5, 3.2), (98, 60, 5.5)):
            trait((x, y), (x, y + 5), "#5B3A26", 1.2)
            for dx, dy, f in ((-0.6, 0.1, 0.8), (0.6, 0.15, 0.75), (0, -0.5, 0.85)):
                disque(x + dx * r, y + dy * r, r * f, r * f * 0.8, "#2F6B45")
                disque(
                    x + dx * r - r * 0.2,
                    y + dy * r - r * 0.25,
                    r * f * 0.6,
                    r * f * 0.42,
                    "#4E8E52",
                )

        # 2.4 -- Basilique, drapeau et ombres ----------------------------------
        remplir(poly([(34, 74), (58, 62), (72, 64), (50, 78)]), QColor(75, 28, 25, 80))
        campanile()
        toit()
        facade()
        trait((87, 70), (95, 71.8), QColor(75, 28, 25, 110), 0.7)
        drapeau(87.0, 70)

        # 2.5 -- Flaque et reflet du sapeur ------------------------------------
        flaque = forme(
            (57, 96.5),
            (62, 92.0, 76, 93.2),
            (92, 90.5, 97, 95.0),
            (96, 100.0, 80, 99.4),
            (60, 100.5, 57, 96.5),
        )
        remplir(flaque, degrade((0, 92), (0, 100), "#B9B3A8", "#7E9DA8"))
        painter.save()
        painter.setClipPath(flaque, Qt.ClipOperation.IntersectClip)
        painter.save()
        painter.setOpacity(0.5)
        sapeur(-1)
        painter.restore()
        for x, y, long in ((60, 97.0, 7), (86, 96.0, 8), (68, 99.0, 10)):
            trait((x, y), (x + long, y), QColor(230, 242, 240, 180), 0.25)
        painter.restore()
        tracer(flaque, "#7A3524", 0.4)

        # Ombre portée du sapeur, à l'opposé du soleil.
        remplir(
            forme((72, 95.2), (86, 93.4), (101, 90.0), (101, 94.0), (88, 96.0)),
            QColor(60, 20, 20, 70),
        )
        sapeur()

        # 2.6 -- Lisière de forêt et gorille -----------------------------------
        for x, y, long, large, angle, couleur in (
            (-2, 99, 33, 8.0, -74, "#2C6B43"),
            (-3, 90, 22, 6.0, -48, "#1F5737"),
            (27, 102, 24, 6.5, -68, "#2C6B43"),
            (-3, 80, 16, 4.6, -18, "#347749"),
            (31, 102, 19, 5.0, -36, "#1F5737"),
        ):
            feuille(x, y, long, large, angle, couleur)
        gorille()
        for x, y, long, large, angle, couleur in (
            (-3, 101, 20, 5.4, -32, "#3E8A50"),
            (20, 103, 17, 4.8, -52, "#4A9856"),
            (35, 102, 14, 4.0, -12, "#3E8A50"),
            (4, 104, 14, 4.4, -78, "#54A25C"),
        ):
            feuille(x, y, long, large, angle, couleur)

    finally:
        painter.restore()
