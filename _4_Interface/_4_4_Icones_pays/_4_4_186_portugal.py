################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.186 – Portugal (Palais national de la Pena, Sintra)                      #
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


def draw_portugal_icon(
    painter: QPainter,
    centre: QPointF,
    taille: float,
    avec_ciel: bool = True,
):
    """
    Dessine le palais de la Pena dans une zone locale de 100 x 100.

    Plans successifs : ciel et Atlantique, château des Maures, brume, palais
    sur ses rochers, forêt de Sintra (fougères, hortensias, camélias) et
    drapeau. La lumière vient de la droite. La densité suit la taille.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 400))

    # 1.1 -- Outils ------------------------------------------------------------

    def poly(*points):
        path = QPainterPath(QPointF(*points[0]))
        for p in points[1:]:
            path.lineTo(*p)
        path.closeSubpath()
        return path

    def rect(x, y, l, h):
        return poly((x, y), (x + l, y), (x + l, y + h), (x, y + h))

    def courbe(depart, *segments, ferme=True):
        path = QPainterPath(QPointF(*depart))
        for s in segments:
            path.cubicTo(*s)
        if ferme:
            path.closeSubpath()
        return path

    def rgba(c, a=255):
        q = QColor(c)
        q.setAlpha(a)
        return q

    def degrade(y1, y2, *couleurs):
        g = QLinearGradient(0, y1, 0, y2)
        for i, c in enumerate(couleurs):
            g.setColorAt(i / (len(couleurs) - 1), QColor(c))
        return g

    def volume(x, l, ombre, teinte, clair):
        """Dégradé horizontal d'un corps cylindrique éclairé par la droite."""
        g = QLinearGradient(x, 0, x + l, 0)
        for pos, c in ((0, ombre), (0.45, teinte), (0.82, clair), (1, teinte)):
            g.setColorAt(pos, QColor(c))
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

    def disque(x, y, r, couleur):
        path = QPainterPath()
        path.addEllipse(QPointF(x, y), r, r)
        remplir(path, couleur)

    def halo(x, y, rx, ry, couleur):
        painter.save()
        painter.translate(x, y)
        painter.scale(rx / 10, ry / 10)
        g = QRadialGradient(QPointF(0, 0), 10)
        g.setColorAt(0, couleur)
        g.setColorAt(1, rgba(couleur, 0))
        disque(0, 0, 10, g)
        painter.restore()

    # 1.2 -- Ciel, Atlantique et château des Maures ----------------------------

    def nuage(x, y, e, graine):
        alea = random.Random(graine)
        path = QPainterPath()
        path.setFillRule(Qt.FillRule.WindingFill)
        for i in range(11):
            r = (3.4 - abs(i - 5) * 0.42) * e * alea.uniform(0.8, 1.25)
            path.addEllipse(QPointF(x + (i - 5) * 2.1 * e, y - r * 0.55), r, r)
        path = path.simplified().intersected(
            rect(x - 20 * e, y - 12 * e, 40 * e, 12 * e)
        )
        remplir(path, degrade(y - 7 * e, y, "#FFF1E6", "#F6BFAE", "#A983AE"))
        remplir(
            path.subtracted(path.translated(-0.8 * e, 0.7 * e)), rgba("#FFE7A6", 235)
        )

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 72),
            degrade(0, 66, "#24437F", "#4F79B4", "#A7B4D2", "#F9C3A6", "#FFDFA0"),
        )
        halo(91, 33, 48, 40, rgba("#FFD885", 185))
        for i in range(16):
            a = math.radians(i * 22.5 + 9)
            remplir(
                poly(
                    (91, 33),
                    (91 + 60 * math.cos(a - 0.04), 33 + 60 * math.sin(a - 0.04)),
                    (91 + 60 * math.cos(a + 0.04), 33 + 60 * math.sin(a + 0.04)),
                ),
                rgba("#FFF0C0", 22),
            )
        disque(91, 33, 5.6, "#FFF8D6")
        nuage(40, 12, 0.75, 4)
        nuage(77, 17, 0.55, 8)
        nuage(10, 33, 0.9, 6)
        nuage(94, 52, 0.8, 3)
        for x, y, e in ((47, 20, 0.8), (51, 23, 0.55), (35, 16, 0.45), (75, 9, 0.5)):
            trait(
                courbe(
                    (x - 3 * e, y),
                    (x - 2 * e, y - 2 * e, x - e, y - e, x, y),
                    (x + e, y - e, x + 2 * e, y - 2 * e, x + 3 * e, y),
                    ferme=False,
                ),
                "#2A2F52",
                0.5 * e,
            )

    def lointains():
        # Atlantique à l'horizon
        painter.fillRect(QRectF(62, 62, 38, 14), degrade(62, 76, "#FFD9A0", "#6F93B4"))
        alea = random.Random(12)
        for _ in range(int(50 * densite) + 8):
            x, y = alea.gauss(91, 5), alea.uniform(62.4, 69)
            ligne(x - 1, y, x + 1, y, rgba("#FFF7CE", 220), 0.3)
        remplir(
            courbe(
                (52, 76),
                (62, 68, 70, 70, 78, 68),
                (86, 64, 92, 72, 101, 68),
                (101, 80, 101, 84, 101, 86),
                (84, 86, 68, 86, 52, 86),
            ),
            "#7F86AC",
        )

    def chateau_des_maures():
        remplir(
            courbe(
                (-2, 52),
                (6, 45, 10, 50, 15, 51),
                (22, 52, 25, 62, 38, 70),
                (38, 80, 38, 84, 38, 86),
                (24, 86, 10, 86, -2, 86),
            ),
            degrade(46, 80, "#6D7199", "#4C6077"),
        )
        mur = (
            (-1, 51.5),
            (4, 48),
            (8, 49.2),
            (12, 50.8),
            (16, 51.5),
            (20, 55.5),
            (24, 60.5),
            (29, 64),
        )
        for (x1, y1), (x2, y2) in zip(mur, mur[1:]):
            remplir(
                poly((x1, y1 - 1.8), (x2, y2 - 1.8), (x2, y2 + 0.4), (x1, y1 + 0.4)),
                "#8F89AD",
            )
            for k in range(3):
                t = (k + 0.3) / 3
                x, y = x1 + (x2 - x1) * t, y1 + (y2 - y1) * t - 1.8
                remplir(rect(x, y - 0.9, 0.75, 1), "#A59CBB")
            ligne(x1, y1 - 1.8, x2, y2 - 1.8, "#F5C9AE", 0.3)
        for x, y, h in ((3, 48.6, 7), (14.5, 51, 6), (25, 61, 5.5)):
            remplir(
                rect(x - 1.8, y - h, 3.6, h),
                volume(x - 1.8, 3.6, "#6E6A92", "#8F89AD", "#C9AFC0"),
            )
            for k in range(3):
                remplir(rect(x - 2 + k * 1.5, y - h - 1, 1, 1.1), "#A59CBB")
            remplir(rect(x - 0.35, y - h + 1.6, 0.7, 1.4), "#4A4770")

    # 1.3 -- Détails d'architecture --------------------------------------------

    def pierres(zone, graine, pas=1.5, force=1.0):
        """Appareil de pierre : blocs nuancés et joints, limités à la zone."""
        if not detail:
            return
        alea = random.Random(graine)
        r = zone.boundingRect()
        painter.save()
        painter.setClipPath(zone, Qt.ClipOperation.IntersectClip)
        y, rang = r.top(), 0
        while y < r.bottom():
            x = r.left() - (rang % 2) * pas
            while x < r.right():
                v = alea.random()
                if v < 0.2:
                    remplir(
                        rect(x, y, pas * 2, pas), rgba("#FFF3DC", int(v * 260 * force))
                    )
                elif v > 0.82:
                    remplir(rect(x, y, pas * 2, pas), rgba("#3B2038", int(40 * force)))
                ligne(x, y, x, y + pas, rgba("#4A2A3A", int(75 * force)), 0.14)
                x += pas * 2
            ligne(r.left(), y, r.right(), y, rgba("#4A2A3A", int(75 * force)), 0.14)
            y += pas
            rang += 1
        painter.restore()

    def arc_forme(cx, y, l, h, forme):
        x1, x2, r = cx - l / 2, cx + l / 2, l / 2
        path = QPainterPath(QPointF(x1, y + h))
        if forme == "ogive":
            path.lineTo(x1, y + l * 0.75)
            path.quadTo(QPointF(x1, y + l * 0.2), QPointF(cx, y))
            path.quadTo(QPointF(x2, y + l * 0.2), QPointF(x2, y + l * 0.75))
        elif forme == "fer":  # arc outrepassé mauresque
            path.lineTo(cx - r * 0.82, y + r * 1.57)
            path.arcTo(QRectF(x1, y, l, l), 215, -250)
            path.lineTo(cx + r * 0.82, y + r * 1.57)
        else:
            path.lineTo(x1, y + r)
            path.arcTo(QRectF(x1, y, l, l), 180, -180)
        path.lineTo(x2, y + h)
        path.closeSubpath()
        return path

    def fenetre(cx, y, l, h, forme="arc", cadre="#F3E3C6"):
        remplir(arc_forme(cx, y - 0.55, l + 1.1, h + 0.55, forme), cadre)
        vitre = arc_forme(cx, y, l, h, forme)
        remplir(vitre, degrade(y, y + h, "#1C2348", "#3E3456", "#C97F62"))
        if detail:
            ligne(cx, y + 0.4, cx, y + h, cadre, 0.32)
            ligne(cx - l / 2, y + h * 0.58, cx + l / 2, y + h * 0.58, cadre, 0.28)
            ligne(
                cx + l * 0.12,
                y + h * 0.75,
                cx + l * 0.38,
                y + h * 0.3,
                rgba("#FFE9C0", 150),
                0.28,
            )
        remplir(rect(cx - l / 2 - 0.8, y + h, l + 1.6, 0.6), cadre)

    def corniche(x, y, l, clair="#F6E5C4"):
        """Bandeau saillant porté par une file de petits corbeaux."""
        remplir(rect(x, y + 0.9, l, 1.1), rgba("#3A1E35", 120))
        px = x + 0.2
        while px < x + l - 0.7:
            remplir(
                poly(
                    (px, y + 0.8),
                    (px + 0.75, y + 0.8),
                    (px + 0.55, y + 2.1),
                    (px + 0.2, y + 2.1),
                ),
                clair,
            )
            px += 1.45
        remplir(rect(x - 0.4, y, l + 0.8, 1), clair)
        ligne(x - 0.4, y + 1, x + l + 0.4, y + 1, "#8D6A66", 0.22)

    def creneaux(x, y, l, teinte, clair):
        n = max(2, int(l / 2.4))
        pas = l / n
        for i in range(n):
            px = x + i * pas + pas * 0.18
            w = pas * 0.64
            remplir(rect(px, y - 1.9, w, 1.9), teinte)
            remplir(
                poly(
                    (px - 0.15, y - 1.9), (px + w / 2, y - 3), (px + w + 0.15, y - 1.9)
                ),
                clair,
            )
            ligne(px + w, y - 1.9, px + w, y, clair, 0.28)

    def dome(cx, base, l, h, ombre, teinte, clair, cotes=8):
        """Coupole bulbeuse côtelée avec son épi de faîtage."""
        forme = courbe(
            (cx - l / 2, base),
            (
                cx - l * 0.64,
                base - h * 0.42,
                cx - l * 0.42,
                base - h * 0.82,
                cx - l * 0.07,
                base - h * 0.9,
            ),
            (cx - l * 0.02, base - h * 0.93, cx, base - h * 0.96, cx, base - h),
            (
                cx,
                base - h * 0.96,
                cx + l * 0.02,
                base - h * 0.93,
                cx + l * 0.07,
                base - h * 0.9,
            ),
            (
                cx + l * 0.42,
                base - h * 0.82,
                cx + l * 0.64,
                base - h * 0.42,
                cx + l / 2,
                base,
            ),
        )
        remplir(forme, volume(cx - l * 0.56, l * 1.12, ombre, teinte, clair))
        painter.save()
        painter.setClipPath(forme, Qt.ClipOperation.IntersectClip)
        for i in range(1, cotes):
            u = -math.cos(math.pi * i / cotes) / 2  # côtes resserrées sur les bords
            cote = QPainterPath(QPointF(cx + u * l, base))
            cote.quadTo(
                QPointF(cx + u * l * 1.45, base - h * 0.7), QPointF(cx, base - h)
            )
            trait(cote, rgba(ombre, 190), 0.32)
            if detail and u > 0:
                trait(cote.translated(0.45, 0), rgba("#FFF6CF", 150), 0.22)
        painter.restore()
        remplir(rect(cx - l / 2 - 0.5, base - 0.5, l + 1, 1.2), "#F6E5C4")
        ligne(cx, base - h, cx, base - h - 3.4, "#C8912E", 0.45)
        for dy, r in ((0.7, 0.9), (2.2, 0.55), (3.5, 0.35)):
            disque(cx, base - h - dy, r, "#F7C948")
            disque(cx + r * 0.3, base - h - dy - r * 0.3, r * 0.4, "#FFF3B0")

    def echauguette(cx, y, l, h, ombre, teinte, clair):
        """Petite tourelle d'angle en encorbellement, coiffée d'une coupole."""
        remplir(
            poly(
                (cx - l / 2, y + h),
                (cx + l / 2, y + h),
                (cx + l * 0.16, y + h + l * 0.9),
                (cx - l * 0.16, y + h + l * 0.9),
            ),
            volume(cx - l / 2, l, ombre, teinte, clair),
        )
        remplir(rect(cx - l / 2, y, l, h), volume(cx - l / 2, l, ombre, teinte, clair))
        corniche(cx - l / 2, y + h - 0.6, l)
        remplir(arc_forme(cx + l * 0.08, y + 1.4, l * 0.24, h * 0.45, "arc"), "#2A2148")
        dome(cx, y + 0.2, l * 1.08, l * 0.95, "#A5661F", "#E9A82F", "#FFE27A", 6)

    # 1.4 -- Rochers et palais -------------------------------------------------

    def rochers():
        remplir(
            courbe(
                (-2, 90),
                (10, 80, 12, 66, 28, 64),
                (44, 60, 62, 62, 76, 63),
                (90, 64, 90, 78, 102, 82),
                (102, 94, 102, 98, 102, 101),
                (68, 101, 34, 101, -2, 101),
            ),
            "#1C3F40",
        )
        alea = random.Random(17)

        def bloc(x, y, l, h):
            """Bloc de granit : face à l'ombre à gauche, faces éclairées à droite."""

            def j(v):
                return v + alea.uniform(-0.09, 0.09)

            def p(dx, dy):
                return (x + j(dx) * l, y - j(dy) * h)

            pg, hg, sommet, hd, pd = (
                p(-0.5, 0),
                p(-0.42, 0.6),
                p(-0.05, 1),
                p(0.38, 0.72),
                p(0.52, 0),
            )
            coeur, pied = p(0.04, 0.52), p(-0.02, 0)
            remplir(
                poly(pg, hg, sommet, hd, pd), degrade(y - h, y, "#B89C9C", "#6A5A76")
            )
            remplir(poly(pg, hg, sommet, coeur, pied), rgba("#33294E", 120))
            remplir(poly(sommet, hd, coeur), "#F6D2AC")
            remplir(poly(coeur, hd, pd), rgba("#FFC795", 120))
            trait(poly(pg, hg, sommet, hd, pd), rgba("#3B2C50", 150), 0.28)
            if detail:
                for dx, dy in ((-0.28, 0.55), (0.22, 0.45)):
                    ligne(
                        x + dx * l,
                        y - dy * h,
                        x + (dx + 0.07) * l,
                        y - (dy - 0.22) * h,
                        rgba("#342548", 170),
                        0.28,
                    )
                for _ in range(int(9 * densite) + 2):  # mousse au creux des blocs
                    disque(
                        x + alea.uniform(-0.45, 0.45) * l,
                        y - alea.uniform(0, 0.25) * h,
                        alea.uniform(0.3, 0.8),
                        rgba(alea.choice(("#4F7A3E", "#7C9A48")), 220),
                    )

        for base, pas, h0 in ((76, 8.5, 9), (81, 9.5, 9), (87, 10.5, 10)):
            x = 8 + alea.uniform(-2, 2)
            while x < 96:
                bloc(
                    x,
                    base + alea.uniform(-1.5, 1.5),
                    alea.uniform(9, 15),
                    h0 * alea.uniform(0.75, 1.15),
                )
                x += pas * alea.uniform(0.75, 1.15)

    def tour_mauresque():
        """Tour octogonale de l'ancien monastère, à gauche."""
        for x, l, c in (
            (20.5, 2.6, "#8E4652"),
            (23.1, 4.4, "#C96A62"),
            (27.5, 2.6, "#E79A7C"),
        ):
            remplir(rect(x, 31, l, 33), c)
        pierres(rect(20.5, 31, 9.6, 33), 61)
        corniche(20.3, 30, 10)
        fenetre(25.3, 34.5, 2.6, 5.6, "fer")
        dome(25.3, 30.2, 10, 10.5, "#8E4652", "#D9776B", "#FFC09A", 8)

    def aile_du_monastere():
        face = rect(17, 44, 21, 20)
        remplir(face, volume(17, 24, "#66527C", "#9583A8", "#C3AFC9"))
        if detail:  # azulejos
            painter.save()
            painter.setClipPath(face, Qt.ClipOperation.IntersectClip)
            for j in range(15):
                for i in range(16):
                    x = 17 + i * 1.5 + (j % 2) * 0.75
                    y = 45 + j * 1.3
                    remplir(
                        poly((x, y - 0.65), (x + 0.7, y), (x, y + 0.65), (x - 0.7, y)),
                        rgba("#35508F" if (i + j) % 3 else "#E9DFF0", 150),
                    )
            painter.restore()
        creneaux(17, 44, 21, "#9583A8", "#DCC9DC")
        corniche(17, 43.8, 21)
        for x in (21, 27.5, 34):
            fenetre(x, 49, 3.1, 8.5, "ogive")

    def grande_tour():
        remplir(
            rect(37.5, 33, 16, 31), volume(37.5, 16, "#B5702C", "#EDB13B", "#FFD86B")
        )
        pierres(rect(37.5, 33, 16, 31), 71, 1.35, 0.7)
        corniche(37.5, 45.5, 16)
        for x, l in ((41.2, 2.6), (46, 3.2), (50.4, 2.2)):
            fenetre(x, 37, l, 6.2, "arc")
            fenetre(x, 50.5, l, 7, "ogive")
        creneaux(36.8, 32, 17.4, "#E3A334", "#FFE08A")
        corniche(36.8, 31.8, 17.4)
        remplir(
            rect(39.8, 24.5, 11.4, 6),
            volume(39.8, 11.4, "#B5702C", "#EDB13B", "#FFD86B"),
        )
        for x in (42.3, 45.5, 48.7):
            fenetre(x, 26, 1.7, 3.6)
        dome(45.5, 24.6, 13, 11.5, "#4C4F7A", "#8F8FB0", "#E6D4D8", 12)

    def tour_horloge():
        flanc = poly((55, 24), (59, 21), (59, 64), (55, 64))
        face = rect(59, 21, 13, 43)
        remplir(flanc, degrade(21, 64, "#8D2B38", "#66202F"))
        remplir(face, volume(59, 17, "#B03A3D", "#D4524A", "#F07A5A"))
        pierres(face, 81, 1.4, 0.8)
        pierres(flanc, 82, 1.4, 0.6)
        corniche(59, 33.5, 13)
        corniche(59, 49, 13)
        for x in (62.6, 68.4):
            fenetre(x, 37, 3, 9, "ogive")
        for x in (62, 65.5, 69):
            fenetre(x, 53, 2.1, 6, "arc")
        remplir(rect(55.2, 29, 2.6, 4), "#4A1C36")
        fenetre(57, 38, 1.8, 6, "arc", "#C9A898")

        disque(65.5, 27.6, 4.3, "#F6E5C4")
        disque(65.5, 27.6, 3.5, "#C8912E")
        disque(65.5, 27.6, 3.1, "#FFF9E8")
        for i in range(12):
            a = math.radians(i * 30)
            ligne(
                65.5 + 2.35 * math.cos(a),
                27.6 + 2.35 * math.sin(a),
                65.5 + 2.85 * math.cos(a),
                27.6 + 2.85 * math.sin(a),
                "#3A2340",
                0.28,
            )
        ligne(65.5, 27.6, 65.5, 25.4, "#3A2340", 0.45)
        ligne(65.5, 27.6, 67.1, 28.5, "#3A2340", 0.45)
        disque(65.5, 27.6, 0.4, "#C8912E")

        creneaux(56, 21, 17, "#C4464A", "#FFB08A")
        corniche(55.6, 20.6, 17)
        for x in (57, 71.6):
            echauguette(x, 14.6, 3.8, 6, "#8D2B38", "#C9484A", "#F59A72")
        remplir(
            rect(61.5, 13.5, 6, 6), volume(61.5, 6, "#9C333B", "#D4524A", "#F07A5A")
        )
        fenetre(64.5, 14.8, 1.8, 3.6)
        dome(64.5, 13.6, 7.4, 6.2, "#8E4652", "#D9776B", "#FFC09A", 6)

    def aile_des_arcades():
        remplir(rect(82, 33, 8.5, 31), volume(82, 8.5, "#B5702C", "#EDB13B", "#FFD86B"))
        pierres(rect(82, 33, 8.5, 31), 91, 1.3, 0.7)
        corniche(81.6, 32.6, 9.3)
        fenetre(86.3, 36, 2.6, 6, "fer")
        dome(86.3, 32.8, 9.4, 9, "#A5661F", "#E9A82F", "#FFE27A", 8)

        face = rect(70, 43, 16, 21)
        remplir(face, volume(70, 19, "#C9862F", "#F2BC45", "#FFDF7A"))
        pierres(face, 92, 1.3, 0.7)
        creneaux(70, 43, 16, "#EAAE3A", "#FFE9A0")
        corniche(70, 42.8, 16)
        for x in (73.2, 78, 82.8):  # loggia à arcs outrepassés
            remplir(arc_forme(x, 47.4, 4.9, 13, "fer"), "#F8E9CB")
            remplir(
                arc_forme(x, 48.2, 3.5, 12.2, "fer"),
                degrade(51, 61, "#2A2148", "#7A4A55"),
            )
            if detail:
                for k in range(7):  # claveaux alternés
                    a = math.radians(200 - k * 37)
                    disque(
                        x + 2.1 * math.cos(a),
                        49.85 - 2.1 * math.sin(a),
                        0.34,
                        "#C4464A",
                    )
        for x in (70.8, 75.6, 80.4, 85.2):
            remplir(rect(x - 0.35, 51.5, 0.7, 9), "#FFF4DC")
            remplir(rect(x - 0.65, 51, 1.3, 0.7), "#FFF4DC")

    def remparts():
        mur = poly(
            (13, 60),
            (38, 58.5),
            (60, 60),
            (92, 58),
            (93, 69),
            (70, 71.5),
            (40, 70),
            (12, 71),
        )
        remplir(mur, degrade(58, 71, "#E3C7A8", "#8B7183"))
        pierres(mur, 33, 1.55)
        for x1, x2, y in (
            (13, 25.5, 60.2),
            (25.5, 38, 59.4),
            (38, 49, 59.6),
            (61, 76, 59.6),
            (76, 92, 58.8),
        ):
            creneaux(x1, y, x2 - x1, "#D9BD9F", "#FFE6C4")
        for x in (21, 31, 75, 83):
            remplir(arc_forme(x, 63.5, 1.5, 4, "arc"), "#3A2A48")
        echauguette(13.8, 53.5, 5.4, 8, "#8B6F7E", "#D3B496", "#FFE3BC")
        echauguette(92, 51.5, 5.4, 8, "#8B6F7E", "#D3B496", "#FFE3BC")

    def porte_mauresque():
        face = rect(46, 52, 17, 19)
        remplir(face, volume(46, 20, "#8F7688", "#CFB29C", "#F4D6B0"))
        if detail:  # pierres à pointes de diamant
            for j in range(8):
                for i in range(7):
                    x, y = 47.3 + i * 2.4, 55.2 + j * 2.1
                    remplir(poly((x - 1, y), (x, y - 0.9), (x, y)), "#FFE9C8")
                    remplir(poly((x, y - 0.9), (x + 1, y), (x, y)), "#FFF4DC")
                    remplir(poly((x - 1, y), (x, y + 0.9), (x, y)), "#8A6E7E")
                    remplir(poly((x, y + 0.9), (x + 1, y), (x, y)), "#B09092")
        creneaux(45.6, 52.2, 17.8, "#CFB29C", "#FFE9C8")
        corniche(45.6, 52, 17.8)
        remplir(arc_forme(54.5, 55.5, 11.4, 15.6, "fer"), "#F8E9CB")
        for k in range(11):  # claveaux rouges et crème
            if k % 2 == 0:
                a = 215 - k * 250 / 11
                secteur = QPainterPath(QPointF(54.5, 61.2))
                secteur.arcTo(QRectF(48.9, 55.6, 11.2, 11.2), a, -250 / 11)
                secteur.closeSubpath()
                remplir(secteur, "#B9473B")
        remplir(
            arc_forme(54.5, 57.4, 7.8, 13.8, "fer"),
            degrade(57, 71, "#1B1436", "#5A2F4A", "#FFB45E"),
        )
        halo(54.5, 71, 7, 4, rgba("#FFD27A", 170))

    # 1.5 -- Forêt de Sintra ---------------------------------------------------

    def houppier(x, y, r, palette, alea):
        """Couronne d'arbre faite de petites touches, éclairée en haut à droite."""
        fond, moyen, clair = palette
        disque(x, y, r, fond)
        for _ in range(int(r * r * 3.2 * densite) + 6):
            a, d = alea.uniform(0, 2 * math.pi), math.sqrt(alea.random()) * r
            dx, dy = d * math.cos(a), d * math.sin(a)
            eclaire = (dx - dy) / r + alea.uniform(-0.5, 0.5)
            couleur = clair if eclaire > 0.65 else moyen if eclaire > -0.3 else fond
            disque(x + dx, y + dy, alea.uniform(0.45, 0.95), couleur)

    palettes = (
        ("#123B3A", "#236048", "#76A552"),
        ("#163F35", "#2F6B3F", "#A7B64C"),
        ("#102F3D", "#1D4F55", "#4E8F6C"),
        ("#1D4434", "#457A3A", "#D4B84E"),
    )

    def cypres(x, pied, h):
        forme = courbe(
            (x, pied - h),
            (x + h * 0.2, pied - h * 0.55, x + h * 0.24, pied - h * 0.1, x, pied),
            (x - h * 0.24, pied - h * 0.1, x - h * 0.2, pied - h * 0.55, x, pied - h),
        )
        remplir(forme, volume(x - h * 0.2, h * 0.4, "#0E2A33", "#174440", "#3D7452"))
        if detail:
            alea = random.Random(int(x * 10))
            for _ in range(int(h * 4 * densite)):
                t = alea.random()
                px = x + alea.uniform(-0.14, 0.17) * h * math.sin(
                    math.pi * min(0.95, t + 0.03)
                )
                py = pied - h + t * h
                ligne(
                    px, py, px + 0.3, py - 1.1, "#4F8A58" if px > x else "#1F524A", 0.45
                )

    def foret_haute():
        alea = random.Random(52)
        for x, pied, h in ((8, 73, 17), (13, 75, 12), (95, 72, 16), (90, 74, 11)):
            cypres(x, pied, h)
        for x in range(-2, 106, 6):
            creux = 4 * math.exp(-(((x - 54) / 9) ** 2))  # dégage la porte
            au_bord = x < 16 or x > 88
            y = (73 if au_bord else 81.5 + creux) + alea.uniform(-2, 2)
            houppier(x, y, alea.uniform(3.6, 5.2), alea.choice(palettes), alea)
        for x, y in (
            (23, 72),
            (38, 75),
            (71, 73.5),
            (80, 76),
        ):  # touffes dans les rochers
            houppier(x, y, 2.2, alea.choice(palettes), alea)

    def chemin():
        allee = courbe(
            (52.3, 70.5),
            (50, 76, 66, 80, 58, 86),
            (52, 91, 40, 92, 36, 101),
            (48, 101, 56, 101, 62, 101),
            (60, 94, 72, 90, 68, 83),
            (64, 77, 55, 76, 56.7, 70.5),
        )
        remplir(allee, degrade(70, 101, "#F9D29A", "#A97C78"))
        if detail:
            alea = random.Random(9)
            painter.save()
            painter.setClipPath(allee, Qt.ClipOperation.IntersectClip)
            for _ in range(int(240 * densite)):
                x, y = alea.uniform(36, 72), alea.uniform(71, 101)
                k = 0.3 + (y - 70) * 0.02
                disque(
                    x, y, k, rgba(alea.choice(("#8A5E68", "#FFE9BE", "#B8877A")), 170)
                )
            painter.restore()

    def escalier():
        y, i = 71.0, 0
        while y < 81:
            h = 0.95 + i * 0.09
            l = 4.6 + i * 0.42
            x = 54.5 + i * 0.12
            remplir(
                poly(
                    (x - l, y), (x + l, y), (x + l + 0.4, y + h), (x - l - 0.4, y + h)
                ),
                "#FFE3B5" if i % 2 else "#F2CB98",
            )
            remplir(rect(x - l - 0.4, y + h * 0.68, 2 * l + 0.8, h * 0.32), "#8F6674")
            for s in (-1, 1):  # limons en pierre
                remplir(
                    rect(x + s * (l + 0.5) - 0.65, y - 0.5, 1.3, h + 0.5), "#C9A991"
                )
            y += h
            i += 1

    def foret_basse():
        alea = random.Random(77)
        for x, y in ((38, 85), (44, 87), (41, 82), (70, 85)):
            houppier(x, y, 4.2, alea.choice(palettes), alea)
        for rang, y0 in enumerate((85, 93, 101)):
            for x in range(-3 + rang * 3, 108, 7):
                gauche, droite = ((49, 68), (38, 62), (34, 63))[rang]
                if gauche < x < droite:
                    continue  # laisse le chemin libre
                houppier(
                    x,
                    y0 + alea.uniform(-2.5, 2),
                    alea.uniform(4, 6.2),
                    alea.choice(palettes),
                    alea,
                )

    def fougere_arborescente(x, y, e, graine):
        trait(
            courbe((x - 1, 103), (x + 0.5, y + 16, x - 1, y + 8, x, y), ferme=False),
            "#3A2430",
            1.8 * e,
        )
        alea = random.Random(graine)
        for dx, dy in (
            (-13, 3),
            (-10, -5),
            (-3, -9),
            (5, -8),
            (12, -3),
            (13, 6),
            (-9, 9),
            (7, 10),
        ):
            nervure = QPainterPath(QPointF(x, y))
            nervure.quadTo(
                QPointF(x + dx * e * 0.5, y + (min(0, dy) - 6) * e),
                QPointF(x + dx * e, y + dy * e),
            )
            couleur = alea.choice(("#2F7A45", "#4F9A48", "#1F6446"))
            n = 18 if detail else 9
            for i in range(1, n):
                t = i / n
                p = nervure.pointAtPercent(t)
                a = math.radians(nervure.angleAtPercent(t))
                long = 3.4 * e * (1 - t * 0.75)
                for s in (-1, 1):
                    b = a + s * 1.15
                    ligne(
                        p.x(),
                        p.y(),
                        p.x() + long * math.cos(b),
                        p.y() - long * math.sin(b),
                        couleur,
                        (0.6 if detail else 1.1) * e,
                    )
            trait(nervure, "#B9C45A", 0.35 * e)

    def hortensia(x, y, r, graine):
        alea = random.Random(graine)
        for dx in (-1.2, 1.1, 0):
            remplir(
                courbe(
                    (x, y + r * 0.5),
                    (
                        x + dx * r,
                        y,
                        x + dx * r * 2,
                        y + r,
                        x + dx * r * 1.7,
                        y + r * 1.6,
                    ),
                    (x + dx * r, y + r * 1.6, x + dx * r * 0.4, y + r, x, y + r * 0.5),
                ),
                "#2F7442",
            )
        disque(x, y, r, "#3C4C9C")
        for _ in range(int(r * r * 7 * densite) + 8):
            a, d = alea.uniform(0, 2 * math.pi), math.sqrt(alea.random()) * r
            px, py = x + d * math.cos(a), y + d * math.sin(a) * 0.85
            couleur = alea.choice(("#6F86E0", "#8FA9F2", "#A58BE0", "#C3D4FF"))
            for ox, oy in ((-0.32, 0), (0.32, 0), (0, -0.32), (0, 0.32)):
                disque(px + ox, py + oy, 0.3, couleur)
            disque(px, py, 0.16, "#FFF6C8")

    def camelia(x, y, r):
        for rayon, n, c, rot in (
            (r, 6, "#D6336C", 0),
            (r * 0.7, 5, "#F06595", 30),
            (r * 0.42, 4, "#FF8FB1", 10),
        ):
            for i in range(n):
                a = math.radians(rot + i * 360 / n)
                disque(
                    x + rayon * 0.5 * math.cos(a),
                    y + rayon * 0.5 * math.sin(a),
                    rayon * 0.55,
                    c,
                )
        for i in range(5):
            disque(
                x + r * 0.17 * math.cos(i * 1.26),
                y + r * 0.17 * math.sin(i * 1.26),
                r * 0.11,
                "#FFE066",
            )

    # 1.6 -- Drapeau du Portugal -----------------------------------------------

    def drapeau():
        painter.save()
        painter.translate(3, 3)
        fond = QPainterPath()
        fond.addRoundedRect(QRectF(0, 0, 19.5, 13), 1.3, 1.3)
        trait(fond, "#FFF1D6", 1.5)
        painter.setClipPath(fond, Qt.ClipOperation.IntersectClip)
        painter.fillRect(QRectF(0, 0, 7.8, 13), QColor("#046A38"))
        painter.fillRect(QRectF(7.8, 0, 11.7, 13), QColor("#DA291C"))
        # Sphère armillaire
        for rx, ry, rot in (
            (3.25, 3.25, 0),
            (3.25, 1.1, 0),
            (3.25, 1.3, -32),
            (1.3, 3.25, 0),
        ):
            anneau = QPainterPath()
            anneau.addEllipse(QPointF(0, 0), rx, ry)
            painter.save()
            painter.translate(7.8, 6.5)
            painter.rotate(rot)
            trait(anneau, "#FFE900", 0.42)
            painter.restore()

        # Écu : bordure rouge aux sept châteaux, écu blanc aux cinq quinas
        def ecu(l, haut, bas):
            return courbe(
                (7.8 - l / 2, haut),
                (7.8 - l / 2, haut + 1, 7.8 - l / 2, bas - 2, 7.8 - l / 2, bas - l / 2),
                (
                    7.8 - l / 2,
                    bas + l * 0.15,
                    7.8 + l / 2,
                    bas + l * 0.15,
                    7.8 + l / 2,
                    bas - l / 2,
                ),
                (7.8 + l / 2, bas - 2, 7.8 + l / 2, haut + 1, 7.8 + l / 2, haut),
            )

        remplir(ecu(3.9, 4.1, 8.6), "#DA291C")
        trait(ecu(3.9, 4.1, 8.6), "#FFFFFF", 0.2)
        remplir(ecu(2.4, 4.9, 7.8), "#FFFFFF")
        for x, y in (
            (6.4, 4.5),
            (7.8, 4.5),
            (9.2, 4.5),
            (6.25, 6.2),
            (9.35, 6.2),
            (6.7, 7.8),
            (8.9, 7.8),
        ):
            remplir(rect(x - 0.26, y - 0.26, 0.52, 0.52), "#FFE900")
        for x, y in ((7.8, 5.4), (7.8, 6.3), (7.8, 7.2), (7.05, 6.3), (8.55, 6.3)):
            remplir(rect(x - 0.28, y - 0.36, 0.56, 0.72), "#002D72")
            if taille >= 700:
                for dx, dy in (
                    (-0.13, -0.2),
                    (0.13, -0.2),
                    (0, 0),
                    (-0.13, 0.2),
                    (0.13, 0.2),
                ):
                    disque(x + dx, y + dy, 0.07, "#FFFFFF")
        painter.restore()

    # 1.7 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        if avec_ciel:
            ciel()
        lointains()
        painter.save()
        painter.translate(0, -4)
        chateau_des_maures()
        painter.restore()
        halo(20, 70, 34, 7, rgba("#FFF0E4", 215))
        halo(92, 72, 24, 6, rgba("#FFEBD2", 200))

        rochers()
        tour_mauresque()
        aile_du_monastere()
        grande_tour()
        tour_horloge()
        aile_des_arcades()
        remparts()
        porte_mauresque()

        foret_haute()
        chemin()
        escalier()
        halo(16, 83, 26, 5, rgba("#FBE7E4", 150))
        halo(88, 83, 24, 5, rgba("#FBE7E4", 140))
        foret_basse()
        fougere_arborescente(9, 80, 0.95, 3)
        fougere_arborescente(92, 83, 0.9, 4)
        for x, y, r, g in (
            (23, 92, 4.2, 1),
            (31, 97, 3.4, 2),
            (76, 95, 4, 3),
            (16, 98, 3.2, 4),
            (70, 100, 3, 5),
        ):
            hortensia(x, y, r, g)
        for x, y, r in (
            (35, 91, 2),
            (28, 87, 1.5),
            (72, 89, 1.9),
            (83, 97, 2.2),
            (4, 93, 1.8),
        ):
            camelia(x, y, r)
        drapeau()
    finally:
        painter.restore()
