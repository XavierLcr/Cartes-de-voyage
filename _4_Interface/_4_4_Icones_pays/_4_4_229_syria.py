################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.229 – Syrie                                                             #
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


def draw_syria_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Dessine la Syrie dans une zone locale de 100 x 100.

    Les norias de Hama sur l'Oronte : grandes roues hydrauliques en bois qui
    élèvent l'eau jusqu'aux aqueducs de pierre aux arcs brisés. Derrière, la
    vieille ville aux maisons de calcaire et de basalte, ses coupoles, son
    minaret et ses cyprès ; au premier plan, le jasmin et un grenadier.

    Les roues sont construites en coordonnées polaires : godets, rayons et
    cercles partagent le même centre, et le canal de l'aqueduc passe juste sous
    le sommet de la grande roue.
    """

    densite = max(0.25, min(1.0, taille / 380))

    EAU = 80.0  # niveau de l'Oronte
    AXE_X, AXE_Y, RAYON = 37.0, 58.0, 29.0  # grande noria
    CANAL = AXE_Y - RAYON * 0.86  # dessus de l'aqueduc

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

    def polaire(x, y, r, angle):
        return x + r * math.cos(angle), y + r * math.sin(angle)

    def cercle(x, y, r, couleur, epaisseur):
        path = QPainterPath()
        path.addEllipse(QPointF(x, y), r, r)
        trait(path, couleur, epaisseur)

    def pierres(path, limites, graine, pas=1.7):
        """Assises régulières et joints en quinconce, limités à la façade."""
        x1, y1, x2, y2 = limites
        alea = random.Random(graine)
        painter.save()
        painter.setClipPath(path, Qt.ClipOperation.IntersectClip)
        y, rang = y1, 0
        while y < y2:
            ligne(x1, y, x2, y, rgba("#6E5440", 110), 0.18)
            x = x1 - (pas if rang % 2 else 0)
            while x < x2:
                ligne(x, y, x, y + pas, rgba("#6E5440", 100), 0.16)
                if alea.random() < 0.18:
                    remplir(
                        rect(x + 0.15, y + 0.15, pas * 1.6 - 0.3, pas - 0.3),
                        rgba(alea.choice(("#FFF0CE", "#9A7656")), 90),
                    )
                x += pas * 1.8
            y += pas
            rang += 1
        painter.restore()

    # 1.2 -- Ciel --------------------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, EAU),
            degrade(0, EAU, "#2F5F96", "#5E93BC", "#A8C8CC", "#F2D9AA", "#F6B87C"),
        )
        halo(67, 17, 30, 22, rgba("#FFEAB0", 170))
        ovale(67, 17, 5.0, 5.0, "#FFF4CC")
        alea = random.Random(2290)
        for x, y, l in (
            (-8, 27, 36),
            (33, 9, 34),
            (68, 26, 38),
            (2, 44, 26),
            (75, 8, 26),
        ):
            for k in range(3):
                xx = x + alea.uniform(-3, 5)
                arc(
                    xx,
                    y + k * 1.1,
                    xx + l * 0.5,
                    y - 1.5 + k * 1.1,
                    xx + l * (0.85 - k * 0.15),
                    y + k * 1.2,
                    rgba("#FFF3E0", 120 - k * 30),
                    0.85 - k * 0.2,
                )
        # Colombes.
        for x, y, e in ((80, 17, 1.0), (86, 22, 0.75), (48, 19, 0.8)):
            for s in (-1, 1):
                remplir(
                    courbe(
                        (x, y),
                        (
                            x + s * e,
                            y - 2.2 * e,
                            x + s * 2.4 * e,
                            y - 2.4 * e,
                            x + s * 3.6 * e,
                            y - 1.4 * e,
                        ),
                        (
                            x + s * 2.4 * e,
                            y - 1.0 * e,
                            x + s * 1.4 * e,
                            y + 0.4 * e,
                            x,
                            y + 0.8 * e,
                        ),
                    ),
                    "#FBF7EE",
                )
            ovale(x, y + 0.5 * e, 0.6 * e, 1.0 * e, "#FBF7EE")

    # 1.3 -- Vieille ville de Hama --------------------------------------------

    def cypres(x, pied, h):
        remplir(
            courbe(
                (x, pied),
                (
                    x - h * 0.22,
                    pied - h * 0.15,
                    x - h * 0.12,
                    pied - h * 0.75,
                    x,
                    pied - h,
                ),
                (x + h * 0.12, pied - h * 0.75, x + h * 0.22, pied - h * 0.15, x, pied),
            ),
            degrade(pied - h, pied, "#49663F", "#24412F"),
        )
        arc(
            x - h * 0.04,
            pied - h * 0.82,
            x - h * 0.13,
            pied - h * 0.45,
            x - h * 0.06,
            pied - h * 0.1,
            rgba("#8CA05A", 140),
            0.3,
        )

    def arcade(x, base, largeur, hauteur, couleur):
        """Baie en arc brisé."""
        remplir(
            courbe(
                (x - largeur / 2, base),
                (
                    x - largeur / 2,
                    base - hauteur * 0.3,
                    x - largeur / 2,
                    base - hauteur * 0.5,
                    x - largeur / 2,
                    base - hauteur * 0.6,
                ),
                (
                    x - largeur / 2,
                    base - hauteur * 0.82,
                    x - largeur * 0.2,
                    base - hauteur * 0.92,
                    x,
                    base - hauteur,
                ),
                (
                    x + largeur * 0.2,
                    base - hauteur * 0.92,
                    x + largeur / 2,
                    base - hauteur * 0.82,
                    x + largeur / 2,
                    base - hauteur * 0.6,
                ),
                (
                    x + largeur / 2,
                    base - hauteur * 0.5,
                    x + largeur / 2,
                    base - hauteur * 0.3,
                    x + largeur / 2,
                    base,
                ),
            ),
            couleur,
        )

    def maison(x, largeur, hauteur, graine, coupole=False):
        alea = random.Random(graine)
        base = 72.0
        haut = base - hauteur
        mur = rect(x, haut, largeur, hauteur)
        remplir(mur, alea.choice(("#E8CFA4", "#DDBF93", "#F0DBB4", "#CFAE86")))
        # Ablaq : lits de basalte alternés au bas de la façade.
        for k in range(3):
            remplir(rect(x, base - 1.2 - k * 2.0, largeur, 0.8), "#6A5A58")
        remplir(rect(x - 0.3, haut - 0.5, largeur + 0.6, 0.8), "#FFEBC6")
        if coupole:
            cx, r = x + largeur / 2, largeur * 0.38
            remplir(rect(cx - r, haut - 2.0, 2 * r, 1.6), "#D8BC90")
            remplir(
                courbe(
                    (cx - r, haut - 2.0),
                    (
                        cx - r,
                        haut - 2.0 - r * 1.25,
                        cx + r,
                        haut - 2.0 - r * 1.25,
                        cx + r,
                        haut - 2.0,
                    ),
                ),
                degrade(haut - 2 - r, haut - 2, "#E9E4D8", "#8E9A9C"),
            )
            ligne(cx, haut - 2.0 - r * 0.92, cx, haut - 3.6 - r, "#7A5A30", 0.3)
            ovale(cx, haut - 3.8 - r, 0.35, 0.35, "#D9A441")
        n = max(1, int(largeur / 2.6))
        for k in range(n):
            axe = x + largeur * (k + 0.5) / n
            arcade(axe, haut + 4.0, 1.3, 2.6, "#4A3A40")

    def minaret():
        axe, base = 91.0, 72.0
        fut = rect(axe - 2.4, 27, 4.8, base - 27)
        remplir(fut, degrade_h(axe - 2.4, axe + 2.4, "#F4DFB6", "#B99672"))
        for y in range(31, 72, 5):
            remplir(rect(axe - 2.4, y, 4.8, 1.4), "#6A5A58")
        for y in (38.5, 48.5):
            arcade(axe, y + 3.0, 1.1, 2.8, "#3E3038")
        remplir(rect(axe - 3.4, 26, 6.8, 1.4), "#FFEBC6")
        for k in range(8):
            ligne(axe - 3.2 + k * 0.92, 23.8, axe - 3.2 + k * 0.92, 26, "#7A5A44", 0.22)
        ligne(axe - 3.4, 23.8, axe + 3.4, 23.8, "#7A5A44", 0.35)
        remplir(rect(axe - 1.7, 18.5, 3.4, 7.5), "#E8CFA4")
        arcade(axe, 23.0, 1.4, 3.4, "#3E3038")
        remplir(
            courbe(
                (axe - 2.1, 18.5),
                (axe - 2.6, 15.0, axe - 0.5, 14.6, axe, 12.6),
                (axe + 0.5, 14.6, axe + 2.6, 15.0, axe + 2.1, 18.5),
            ),
            "#7F9296",
        )
        ligne(axe, 12.8, axe, 10.4, "#7A5A30", 0.3)
        arc(axe - 0.6, 9.0, axe, 11.4, axe + 0.6, 9.0, "#D9A441", 0.35)

    def degrade_h(x1, x2, *couleurs):
        g = QLinearGradient(x1, 0, x2, 0)
        for i, couleur in enumerate(couleurs):
            g.setColorAt(i / (len(couleurs) - 1), QColor(couleur))
        return g

    def ville():
        remplir(
            courbe(
                (-2, 62),
                (18, 54, 34, 64, 52, 58),
                (68, 53, 84, 62, 102, 56),
                (102, 62, 102, 74, 102, 74),
                (60, 74, 30, 74, -2, 74),
            ),
            "#B9A383",
        )
        for x, h in ((3, 16), (6.5, 12), (55, 17), (71, 14), (74.5, 19), (98, 15)):
            cypres(x, 66, h)
        x, i = -2.0, 0
        alea = random.Random(2291)
        while x < 101:
            largeur = alea.uniform(6.0, 10.0)
            maison(x, largeur, alea.uniform(8.0, 15.0), 2292 + i, coupole=i % 3 == 1)
            x += largeur + 0.3
            i += 1
        minaret()
        remplir(rect(-2, 72, 104, EAU - 72), degrade(72, EAU, "#C6A67C", "#80664F"))
        pierres(rect(-2, 72, 104, EAU - 72), (-2, 72, 102, EAU), 2293)
        ligne(-2, 72, 102, 72, "#FFE7BC", 0.6)

    # 1.4 -- Aqueduc ------------------------------------------------------------

    def aqueduc():
        debut_x = AXE_X + 5.5
        arches = ((71.0, 12.0), (88.0, 16.0))  # (axe, ouverture)
        corps_path = QPainterPath()
        corps_path.addRect(QRectF(debut_x, CANAL, 102 - debut_x, EAU - CANAL + 0.5))
        for axe, ouverture in arches:
            trou = QPainterPath(QPointF(axe - ouverture / 2, EAU + 1))
            naissance, cle = CANAL + 17.0, CANAL + 6.0
            trou.lineTo(axe - ouverture / 2, naissance)
            trou.quadTo(QPointF(axe - ouverture / 2, cle + 3.5), QPointF(axe, cle))
            trou.quadTo(
                QPointF(axe + ouverture / 2, cle + 3.5),
                QPointF(axe + ouverture / 2, naissance),
            )
            trou.lineTo(axe + ouverture / 2, EAU + 1)
            trou.closeSubpath()
            corps_path = corps_path.subtracted(trou)
        remplir(corps_path, degrade(CANAL, EAU, "#EBCF9E", "#C9A576", "#937155"))
        pierres(corps_path, (debut_x, CANAL + 3.0, 102, EAU), 2294)
        # Chaîne d'angle qui termine proprement la tête de l'aqueduc.
        y = CANAL + 3.0
        rang = 0
        while y < EAU:
            remplir(
                rect(debut_x, y, 2.6 if rang % 2 else 1.7, 1.55),
                "#F3DAAA" if rang % 2 else "#D8B884",
            )
            y += 1.7
            rang += 1
        # Claveaux des arcs, alternés calcaire et basalte.
        for axe, ouverture in arches:
            naissance, cle = CANAL + 17.0, CANAL + 6.0
            for s in (-1, 1):
                p0 = (axe + s * ouverture / 2, naissance)
                p1 = (axe + s * ouverture / 2, cle + 3.5)
                p2 = (axe, cle)
                points = []
                for k in range(9):
                    t = k / 8
                    points.append(
                        tuple(
                            (1 - t) ** 2 * p0[j]
                            + 2 * (1 - t) * t * p1[j]
                            + t * t * p2[j]
                            for j in (0, 1)
                        )
                    )
                for k, (a, b) in enumerate(zip(points, points[1:])):
                    ligne(*a, *b, "#6A5452" if k % 2 else "#F6DFB2", 1.3)
            for s in (-1, 1):
                remplir(
                    rect(axe + s * ouverture / 2 - 1.1, naissance - 0.4, 2.2, 1.0),
                    "#FFE7BC",
                )
        # Canal : margelle, eau et mousse sur la paroi.
        remplir(rect(debut_x, CANAL - 0.4, 102 - debut_x, 3.0), "#D9B785")
        remplir(rect(debut_x, CANAL, 102 - debut_x, 1.0), "#3F93A0")
        ligne(debut_x, CANAL + 2.6, 102, CANAL + 2.6, "#7A5C46", 0.5)
        ligne(debut_x, CANAL - 0.4, 102, CANAL - 0.4, "#FFEBC2", 0.45)
        alea = random.Random(2295)
        for _ in range(int(34 * densite) + 6):
            x = alea.uniform(debut_x + 3, 101)
            ligne(
                x,
                CANAL + 2.8,
                x + alea.uniform(-0.2, 0.2),
                CANAL + 2.8 + alea.uniform(0.8, 4.0),
                rgba(alea.choice(("#5E7A3E", "#47653A")), 160),
                alea.uniform(0.3, 0.7),
            )

    # 1.5 -- Norias -------------------------------------------------------------

    def support(x, y, r):
        """Massif de maçonnerie qui porte l'axe de la roue."""
        massif = poly(
            (x - r * 0.12, y),
            (x + r * 0.12, y),
            (x + r * 0.42, EAU + 1),
            (x - r * 0.42, EAU + 1),
        )
        remplir(massif, degrade(y, EAU, "#D8B98A", "#8E6E54"))
        pierres(massif, (x - r * 0.42, y, x + r * 0.42, EAU), 2296, 1.6)
        trait(massif, "#6E5440", 0.3)
        arcade(x, EAU + 0.5, r * 0.22, r * 0.42, "#3A2C34")

    def noria(x, y, r, godets, rayons):
        bois, clair, sombre = "#6B4128", "#A86C3C", "#3E2419"
        interieur = r * 0.89
        # Rayons doubles puis contreventements qui forment une étoile.
        for k in range(rayons):
            a = math.tau * k / rayons
            ligne(
                *polaire(x, y, r * 0.08, a),
                *polaire(x, y, interieur, a),
                bois,
                r * 0.034
            )
            ligne(
                *polaire(x, y, r * 0.08, a),
                *polaire(x, y, interieur, a),
                rgba("#D99A5C", 170),
                r * 0.008
            )
            b = math.tau * (k + rayons // 4) / rayons
            ligne(
                *polaire(x, y, r * 0.60, a),
                *polaire(x, y, r * 0.60, b),
                sombre,
                r * 0.016
            )
        for fraction, epaisseur in ((0.60, 0.028), (0.36, 0.022)):
            cercle(x, y, r * fraction, clair, r * epaisseur)
        # Couronne : deux cercles, traverses et godets.
        for k in range(godets):
            a = math.tau * k / godets
            pas = math.tau / godets
            caisse = poly(
                polaire(x, y, interieur, a + pas * 0.08),
                polaire(x, y, r, a + pas * 0.08),
                polaire(x, y, r, a + pas * 0.62),
                polaire(x, y, interieur, a + pas * 0.62),
            )
            remplir(caisse, clair if k % 2 else "#8E5830")
            trait(caisse, sombre, r * 0.008)
            ligne(
                *polaire(x, y, r * 0.955, a + pas * 0.18),
                *polaire(x, y, r * 0.955, a + pas * 0.52),
                "#22150F",
                r * 0.022
            )
            # Aube en saillie, poussée par le courant.
            ligne(
                *polaire(x, y, r, a + pas * 0.72),
                *polaire(x, y, r * 1.065, a + pas * 0.72),
                bois,
                r * 0.028
            )
        cercle(x, y, r, bois, r * 0.03)
        cercle(x, y, interieur, bois, r * 0.032)
        cercle(x, y, r * 0.83, sombre, r * 0.014)
        # Moyeu ferré, dans l'axe exact de la roue.
        ovale(x, y, r * 0.13, r * 0.13, sombre)
        ovale(x, y, r * 0.095, r * 0.095, clair)
        for k in range(8):
            ovale(
                *polaire(x, y, r * 0.067, math.tau * k / 8),
                r * 0.012,
                r * 0.012,
                "#26160F"
            )
        ovale(x, y, r * 0.035, r * 0.035, "#2A1A12")

    def eau_elevee():
        """Gerbe versée dans le canal et ruissellement du côté montant."""
        for k in range(4):
            a = math.radians(-83 + k * 4.5)
            x0, y0 = polaire(AXE_X, AXE_Y, RAYON * 0.97, a)
            arc(
                x0,
                y0,
                x0 + 2.6,
                y0 + 0.2,
                x0 + 3.2,
                CANAL + 0.4,
                rgba("#E8FBFF", 235),
                0.55,
            )
            ovale(x0 + 3.2, CANAL + 0.2, 0.9, 0.35, rgba("#FFFFFF", 200))
        alea = random.Random(2297)
        for _ in range(int(80 * densite) + 15):
            a = math.radians(alea.uniform(125, 215))  # côté gauche, godets pleins
            x0, y0 = polaire(AXE_X, AXE_Y, RAYON * alea.uniform(0.98, 1.07), a)
            if y0 < EAU - 3:
                ligne(
                    x0,
                    y0,
                    x0,
                    min(EAU, y0 + alea.uniform(0.8, 3.6)),
                    rgba("#E4F8FF", alea.randint(110, 220)),
                    alea.uniform(0.18, 0.34),
                )

    def ouvrages():
        aqueduc()
        support(AXE_X, AXE_Y, RAYON)
        noria(AXE_X, AXE_Y, RAYON, 36, 16)
        support(79.0, 71.0, 11.0)
        noria(79.0, 71.0, 11.0, 22, 12)

    # 1.6 -- L'Oronte -----------------------------------------------------------

    def oronte():
        surface = rect(-2, EAU, 104, 22)
        remplir(surface, degrade(EAU, 101, "#7FA89A", "#3F7A72", "#1F4C52"))
        # Reflet exact : les ouvrages retournés autour de la ligne d'eau.
        painter.save()
        painter.setClipRect(QRectF(0, EAU, 100, 20), Qt.ClipOperation.IntersectClip)
        painter.translate(0, 2 * EAU)
        painter.scale(1, -1)
        painter.setOpacity(0.28)
        ouvrages()
        painter.restore()
        alea = random.Random(2298)
        for _ in range(int(200 * densite) + 30):
            y = alea.uniform(EAU + 0.5, 94)
            x = alea.uniform(-2, 100)
            l = alea.uniform(0.6, 1.4) + (y - EAU) * 0.2
            ligne(
                x,
                y,
                x + l,
                y,
                rgba(
                    alea.choice(("#E8FFF2", "#FFE0AA", "#15383E")),
                    alea.randint(60, 170),
                ),
                0.25,
            )
        # Écume là où les roues entrent dans le courant.
        for x, y, r in ((AXE_X, AXE_Y, RAYON), (79.0, 71.0, 11.0)):
            demi = math.sqrt(max(0.0, r * r - (EAU - y) ** 2))
            for entree in (x - demi, x + demi):
                halo(entree, EAU + 0.2, r * 0.2 + 1.5, 1.6, rgba("#FFFFFF", 220))
                for _ in range(int(r * densite) + 6):
                    ovale(
                        entree + alea.uniform(-r * 0.14 - 1, r * 0.14 + 1),
                        EAU + alea.uniform(-0.6, 1.2),
                        alea.uniform(0.15, 0.45),
                        0.25,
                        rgba("#FFFFFF", alea.randint(130, 240)),
                    )
        ligne(-2, EAU, 102, EAU, rgba("#EFFFF6", 110), 0.3)

    # 1.7 -- Berge, jasmin et grenadier ---------------------------------------

    def berge():
        quai = courbe(
            (-2, 92),
            (14, 90, 28, 96, 46, 96.5),
            (64, 97, 82, 90, 102, 91),
            (102, 95, 102, 102, 102, 102),
            (60, 102, 30, 102, -2, 102),
        )
        remplir(quai, degrade(90, 101, "#D5B488", "#9A7A58", "#6E5642"))
        pierres(quai, (-2, 90, 102, 101), 2299, 2.2)
        arc(-2, 92, 14, 90.5, 26, 93.5, "#FFE7BC", 0.5)

    def feuilles(x, y, rx, ry, graine, nombre):
        alea = random.Random(graine)
        for _ in range(int(nombre * densite) + 14):
            a, d = alea.uniform(0, math.tau), math.sqrt(alea.random())
            painter.save()
            painter.translate(x + math.cos(a) * rx * d, y + math.sin(a) * ry * d)
            painter.rotate(alea.uniform(0, 180))
            ovale(
                0,
                0,
                1.25,
                0.55,
                alea.choice(("#24472F", "#35603A", "#4F7C3E", "#79994A")),
            )
            painter.restore()

    def jasmin():
        for x, y, rx, ry, g in (
            (3, 92, 8, 7, 1),
            (12, 96, 9, 5, 2),
            (22, 99, 7, 3.5, 3),
        ):
            ovale(x, y, rx * 0.85, ry * 0.8, "#24472F")
            feuilles(x, y, rx, ry, 2300 + g, 130)
        for x, y, r in (
            (2, 87, 1.25),
            (7.5, 91, 1.05),
            (3, 95.5, 0.95),
            (12, 93.5, 1.2),
            (17, 97, 1.0),
            (10, 98.5, 0.9),
            (23.5, 97.5, 0.9),
            (8, 86.5, 0.8),
        ):
            for k in range(5):
                painter.save()
                painter.translate(x, y)
                painter.rotate(k * 72 + x * 11)
                ovale(0, -r * 0.62, r * 0.34, r * 0.68, "#FFFDF4")
                painter.restore()
            ovale(x, y, r * 0.24, r * 0.24, "#F2C14E")

    def grenade(x, y, r):
        ligne(x, y - r - 1.0, x, y - r * 0.5, "#4A2E22", 0.3)
        g = QRadialGradient(QPointF(x - r * 0.35, y - r * 0.35), r * 1.6)
        for position, couleur in (
            (0.0, "#FF8A66"),
            (0.45, "#D7352F"),
            (1.0, "#7E1726"),
        ):
            g.setColorAt(position, QColor(couleur))
        ovale(x, y, r, r * 0.95, g)
        # Calice en couronne, à la base du fruit.
        remplir(
            poly(
                (x - r * 0.38, y + r * 0.82),
                (x - r * 0.5, y + r * 1.35),
                (x - r * 0.14, y + r * 1.08),
                (x, y + r * 1.42),
                (x + r * 0.14, y + r * 1.08),
                (x + r * 0.5, y + r * 1.35),
                (x + r * 0.38, y + r * 0.82),
            ),
            "#A8262A",
        )

    def grenadier():
        arc(98, 101, 95, 92, 97, 82, "#4A2E22", 1.6)
        for x2, y2 in ((88, 84), (92, 78), (101, 79), (89, 93)):
            arc(96.5, 90, (96.5 + x2) / 2, y2 - 1.0, x2, y2, "#4A2E22", 0.7)
        for x, y, rx, ry, g in (
            (89, 85, 7, 4.5, 1),
            (95, 79, 8, 5, 2),
            (99, 89, 6, 6, 3),
            (90, 94, 6, 3.5, 4),
        ):
            feuilles(x, y, rx, ry, 2310 + g, 110)
        for x, y, r in ((87.5, 87.5, 2.0), (93.5, 82, 1.7), (97, 92.5, 2.2)):
            grenade(x, y, r)

    # 1.8 -- Drapeau syrien ----------------------------------------------------

    def etoile(x, y, r, couleur):
        """Étoile régulière à cinq branches, pointe vers le haut."""
        points = []
        for k in range(10):
            rayon = r if k % 2 == 0 else r * 0.382
            points.append(polaire(x, y, rayon, -math.pi / 2 + k * math.pi / 5))
        remplir(poly(*points), couleur)

    def drapeau():
        painter.save()
        painter.translate(4, 4)
        ombre = QPainterPath()
        ombre.addRoundedRect(QRectF(0.8, 1.0, 22.5, 15.4), 1.45, 1.45)
        remplir(ombre, rgba("#10243F", 115))
        fond = QPainterPath()
        fond.addRoundedRect(QRectF(0, 0, 22.5, 15.4), 1.35, 1.35)
        painter.save()
        painter.setClipPath(fond, Qt.ClipOperation.IntersectClip)
        for i, couleur in enumerate(("#007A3D", "#FFFFFF", "#000000")):
            painter.fillRect(
                QRectF(0, i * 15.4 / 3, 22.5, 15.4 / 3 + 0.05), QColor(couleur)
            )
        for k in (1, 2, 3):
            etoile(22.5 * k / 4, 15.4 / 2 + 0.15, 1.7, "#CE1126")
        painter.restore()
        trait(fond, "#F7F0E3", 0.8)
        trait(fond, "#BDA77F", 0.25)
        ligne(1.2, 15.9, 21.3, 15.9, "#D1B77F", 0.42)
        painter.restore()

    # 1.9 -- Composition générale ----------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        ville()
        ouvrages()
        eau_elevee()
        oronte()
        berge()
        jasmin()
        grenadier()
        drapeau()
    finally:
        painter.restore()
